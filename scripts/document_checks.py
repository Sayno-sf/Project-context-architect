"""Check local inline Markdown links and ATX anchors, without network access.

Not a full Markdown parser: reference links and renderer-specific heading IDs
need human review. Explicit HTML id/name anchors are recognized. Fenced examples
and inline code are excluded.
"""
from __future__ import annotations
import re
from collections.abc import Iterator
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


def prose(text: str) -> str:
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    lines, fence = [], None
    for line in text.splitlines():
        marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if marker:
            token, tail = marker.groups()
            if fence is None:
                # Backtick info strings cannot themselves contain backticks.
                if token[0] == "~" or "`" not in tail:
                    fence = token
                    lines.append("")
                    continue
            elif (token[0] == fence[0] and len(token) >= len(fence)
                  and not tail.strip(" \t")):
                fence = None
                lines.append("")
                continue
        lines.append(line if fence is None else "")
    return "\n".join(lines)


# Match one ATX line, including blank headings that still delimit sections.
ATX_HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+([^\n]*))?$", re.M)
ATX_CLOSER = re.compile(r"(?:^|[ \t]+)#+[ \t]*$")
HEADING_LINK = re.compile(
    r"(?<![\\!])\[([^\[\]\n]+)\]\([ \t]*"
    r"""(?:<[^<>\n]*>|(?:\\.|[^\s()\\]|\([^()\n]*\))*)"""
    r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?[ \t]*\)"""
)


def atx_headings(body: str) -> Iterator[tuple[int, str, int, int]]:
    """Yield level, title, start and end offsets in a fence-stripped body."""
    for match in ATX_HEADING.finditer(body):
        title = ATX_CLOSER.sub("", match[2] or "").strip(" \t")
        yield len(match[1]), title, match.start(), match.end()


def headings(text: str, level: int | None = None) -> list[str]:
    return [title for depth, title, _, _ in atx_headings(prose(text))
            if level is None or depth == level]


def anchors(text: str) -> set[str]:
    counts, result = {}, set()
    for title in headings(text):
        label = HEADING_LINK.sub(r"\1", title)
        slug = re.sub(r"[^\w\- ]", "", label.lower()).replace(" ", "-")
        n = counts.get(slug, 0)
        anchor = slug
        # A literal heading can collide with another heading's generated suffix.
        while anchor in result:
            n += 1
            anchor = f"{slug}-{n}"
        counts[slug] = n
        result.add(anchor)
    class ExplicitAnchors(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if value and (key == "id" or (tag == "a" and key == "name")):
                    result.add(value)
    ExplicitAnchors().feed(prose(text))
    return result


def check_links(files: list[Path]) -> list[str]:
    failures = []
    for md in files:
        if not md.is_file():
            failures.append(f"missing document: {md}")
            continue
        text = prose(md.read_text(encoding="utf-8"))
        text = re.sub(r"(`+).*?\1", "", text)
        for match in re.finditer(r'\]\(([^\s)]+)(?:\s+"[^"]*")?\)', text):
            target = match[1].strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            path = md.parent / unquote(parsed.path) if parsed.path else md
            if not path.exists():
                failures.append(f"{md}: broken link: {target}")
            elif parsed.fragment and path.suffix.lower() == ".md":
                if unquote(parsed.fragment) not in anchors(path.read_text(encoding="utf-8")):
                    failures.append(f"{md}: broken anchor: {target}")
    return failures
