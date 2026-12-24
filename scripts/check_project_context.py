"""Read-only, scoped context checks for real projects (Python 3.10+, stdlib).

No network, writes or project execution. Extra link scans require explicit paths. Exit 0
means mechanical checks passed, not that prose is true. Review warnings and the
document-only handoff questions separately. See references/project-checks.md.
"""
from __future__ import annotations

import argparse
import json
import os
import stat
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

from document_checks import ATX_HEADING, anchors, atx_headings, prose

STATE_SECTIONS = ["Project", "Current Status", "Current Work", "Implemented",
                  "Known Issues", "Non-goals", "Next", "New Session Handoff"]
PROTOCOL_SECTIONS = ["New Session Protocol", "Authority Maintenance Protocol"]
LIMITS = {"state_chars": 12000, "l0_chars": 16000,
          "growth_chars": 2000, "growth_ratio": 0.3}
MAX_BYTES = 2_000_000
MAX_AUDIT_FILES = 1500
MAX_AUDIT_BYTES = 32 * 1024 * 1024
MAX_AUDIT_ENTRIES = 10000
# Inline destinations, including angle brackets and one balanced level of parentheses.
LINK = re.compile(
    r"\]\([ \t]*(<[^<>\n]*>|(?:\\.|[^\s()\\]|\([^()\n]*\))+)"
    r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?[ \t]*\)"""
)
PENDING = re.compile(r"\b(?:pending|in progress|not (?:yet )?(?:complete[d]?|implemented|deployed))\b|未完成|尚未|待完成|待迁移|正在进行", re.I)
DONE = re.compile(r"\b(?:completed|implemented|deployed)\b|已完成|已迁移|已发布", re.I)


def inside(root: Path, name: str) -> Path:
    if Path(name).anchor or ".." in Path(name).parts:
        raise ValueError(f"path outside project scope: {name}")
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"path outside project scope: {name}")
    return path


def read_document(path: Path) -> str:
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"document exceeds {MAX_BYTES} byte inspection limit: {path.name}")
    return path.read_text(encoding="utf-8-sig")


def configuration(root: Path, config: str | None) -> dict:
    raw = {}
    if config:
        raw = json.loads(read_document(inside(root, config)))
    if not isinstance(raw, dict) or set(raw) - {"protocol", "state", "documents", "limits"}:
        raise ValueError("config supports only protocol, state, documents and limits")
    protocol = raw.get("protocol", "AGENTS.md")
    state = raw.get("state", ".architect/PROJECT_STATE.md")
    if not all(isinstance(x, str) and x.endswith(".md") for x in (protocol, state)) or protocol == state:
        raise ValueError("protocol and state must be distinct Markdown paths")
    docs = raw.get("documents")
    if docs is None:
        docs = {protocol: PROTOCOL_SECTIONS, state: STATE_SECTIONS}
        for name in ("ARCHITECTURE.md", "RUNBOOK.md", "DECISIONS.md",
                     "SPEC.md", "ROADMAP.md",
                     "CONTEXT.md", "DOMAIN.md", "PRODUCT.md", "PRODUCT_RULES.md", "LEARNING_RULES.md",
                     "CURRENT_SPRINT.md"):
            path = f".architect/{name}"
            if inside(root, path).exists():
                docs[path] = []
        specs_dir = inside(root, ".architect/specs")
        if specs_dir.is_dir():
            for spec_file in sorted(specs_dir.glob("*.md")):
                if spec_file.is_file():
                    rel = f".architect/specs/{spec_file.name}"
                    inside(root, rel)
                    docs[rel] = []
    if not isinstance(docs, dict) or not {protocol, state} <= docs.keys():
        raise ValueError("documents must map paths to required H2 headings and include protocol/state")
    for name, sections in docs.items():
        if not isinstance(name, str) or not name.endswith(".md"):
            raise ValueError("document paths must end in .md")
        inside(root, name)
        if not isinstance(sections, list) or not all(isinstance(s, str) and s.strip() for s in sections):
            raise ValueError(f"required headings must be a string list: {name}")
        if len(sections) != len(set(sections)):
            raise ValueError(f"duplicate configured headings: {name}")
    extra = raw.get("limits", {})
    if not isinstance(extra, dict) or set(extra) - LIMITS.keys():
        raise ValueError("unknown limits setting")
    limits = LIMITS | extra
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in limits.values()):
        raise ValueError("limits must be positive numbers")
    return {"protocol": protocol, "state": state, "documents": docs, "limits": limits}


def git(root: Path, *args: str, data: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--no-optional-locks", "-C", str(root), *args],
                          input=data, capture_output=True, timeout=10,
                          env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"})


def redirect(path: Path) -> bool:
    # Junctions are not reported by is_symlink() on older Windows Python.
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def audit_documents(root: Path, requested: list[str], owners: set[Path]) -> list[str]:
    """Inventory only explicitly named Markdown files/trees, failing closed on gaps."""
    pending = []
    for name in requested:
        rel = Path(name)
        if not rel.parts or rel.anchor or ".." in rel.parts:
            raise ValueError(f"audit needs a project-relative file or subdirectory: {name!r}")
        entry = root
        for part in rel.parts:
            entry /= part
            if part.casefold() in {".git", ".hg", ".svn"} or not entry.exists():
                raise ValueError(f"unavailable or reserved audit path: {name}")
            if redirect(entry):
                raise ValueError(f"audit cannot traverse redirects: {name}")
        if not entry.is_dir() and (not entry.is_file() or entry.suffix.lower() != ".md"):
            raise ValueError(f"expected Markdown file or directory: {name}")
        pending.append(entry)
    found, seen, total = [], set(), 0
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        if len(seen) > MAX_AUDIT_ENTRIES:
            raise ValueError("audit entry limit exceeded; narrow the requested paths")
        if redirect(path) or path.name.casefold() in {".git", ".hg", ".svn"}:
            raise ValueError(f"redirect or nested repository in audit scope: {path.relative_to(root)}")
        if path.is_dir():
            for child in path.iterdir():
                if len(pending) + len(seen) >= MAX_AUDIT_ENTRIES:
                    raise ValueError("audit entry limit exceeded; narrow the requested paths")
                pending.append(child)
        elif path.suffix.lower() == ".md" and path not in owners:
            if not path.is_file():
                raise ValueError(f"not a regular Markdown file: {path.relative_to(root)}")
            found.append(path.relative_to(root).as_posix())
            total += path.stat().st_size
            if len(found) > MAX_AUDIT_FILES or total > MAX_AUDIT_BYTES:
                raise ValueError("audit file or byte limit exceeded; narrow the requested paths")
    return sorted(found)


def state_changes(root: Path, state: str) -> dict:
    """Use committed path metadata only. A new commit need not affect the state page."""
    name = inside(root, state).relative_to(root).as_posix()
    last = git(root, "log", "-1", "--format=%H", "--", ":(literal)" + name)
    if last.returncode or not last.stdout.strip():
        raise ValueError("no local Git history for the configured state file")
    commit = last.stdout.decode("ascii").strip()
    result = git(root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                 "--relative", "--name-only", "-z", commit, "HEAD", "--", ".")
    if result.returncode:
        raise ValueError("cannot compare local HEAD with the last state commit")
    changed = [p.decode("utf-8", "replace") for p in result.stdout.split(b"\0")
               if p and not p.lower().endswith(b".md")]
    return {"commit": commit, "count": len(changed), "sample": changed[:12]}


def link_path(root: Path, source: Path, raw: str) -> Path | None:
    """Reject lexical escapes (including Windows shares) before any filesystem probe."""
    name = Path(unquote(raw))
    if name.anchor:
        return None
    dest = Path(os.path.abspath(source.parent / name)) if raw else source
    if not dest.is_relative_to(root):
        return None
    resolved = dest.resolve()
    return resolved if resolved.is_relative_to(root) else None


def check_document_links(root, name, body, add, counts, anchor_cache):
    path = inside(root, name)
    for line_no, line in enumerate(body.splitlines(), 1):
        visible = re.sub(r"(\x60+).*?\1", "", line)
        for match in LINK.finditer(visible):
            target = match[1].strip("<>")
            try:
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                dest = link_path(root, path, parsed.path)
            except (OSError, ValueError, RuntimeError):
                add("error", "invalid-link", name, f"Invalid local link: {target}", line_no)
                continue
            if dest is None:
                counts["outside"] += 1
                add("warning", "external-link-unchecked", name, f"Outside project; not read: {target}", line_no)
                continue
            counts["local"] += 1
            if not dest.exists():
                add("error", "broken-link", name, f"Missing target: {target}", line_no)
            elif parsed.fragment and dest.suffix.lower() == ".md":
                counts["anchors"] += 1
                try:
                    if dest not in anchor_cache:
                        target_text = read_document(dest)
                        custom = bool(re.search(r"\{#[^}]+\}|(?m:^.+\n[=-]{3,}\s*$)", prose(target_text)))
                        anchor_cache[dest] = anchors(target_text), custom
                    ids, custom = anchor_cache[dest]
                    if unquote(parsed.fragment) not in ids:
                        if custom:
                            add("warning", "anchor-unverified", name, f"Target uses unsupported heading syntax; validate manually: {target}", line_no)
                        else:
                            add("error", "broken-anchor", name, f"Missing section anchor: {target}", line_no)
                except (OSError, UnicodeError, ValueError) as exc:
                    add("error", "anchor-unreadable", name, str(exc), line_no)
        if re.search(r"\]\[[^\]]*\]|^\s*\[[^\]]+\]:", visible):
            add("warning", "markdown-review", name, "Reference links need manual validation", line_no)
        if match := re.fullmatch(r"@([^\s]+\.md)\s*", visible):
            target = link_path(root, path, match[1])
            if target is None:
                add("warning", "external-import-unchecked", name, f"Outside project; not read: {match[1]}", line_no)
            elif not target.is_file():
                add("error", "broken-import", name, f"Missing protocol import: {match[1]}", line_no)


def inspect(root: Path, config: str | None = None, baseline_ref: str | None = None, *,
            audit_links: list[str] | None = None, since_state: bool = False) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project root is not a directory")
    cfg = configuration(root, config)
    extras = audit_documents(root, audit_links or [], {inside(root, p) for p in cfg["documents"]})
    link_only = []
    anchor_cache = {}
    counts = {"local": 0, "anchors": 0, "outside": 0}
    findings = []
    texts = {}
    metrics = {}

    def add(level, code, path, message, line=None):
        findings.append(dict(level=level, code=code, path=path, line=line, message=message))

    for name, required in cfg["documents"].items():
        path = inside(root, name)
        try:
            text = read_document(path)
        except (OSError, UnicodeError, ValueError) as exc:
            add("error", "document-unreadable", name, str(exc))
            continue
        texts[name] = text
        metrics[name] = {"chars": len(text), "lines": len(text.splitlines())}
        body = prose(text)
        sections = [(title, start, end) for level, title, start, end in atx_headings(body)
                    if level == 2]
        for heading in required:
            matches = [(start, end) for title, start, end in sections if title == heading]
            if len(matches) != 1:
                add("error", "required-section", name, f"Expected one H2 section: {heading}; found {len(matches)}")
            else:
                start, end = matches[0]
                following = next((offset for _, offset, _ in sections if offset > start), len(body))
                content = ATX_HEADING.sub("", body[end + 1:following]).strip()
                if not content:
                    add("error", "empty-section", name, f"Required section has no prose: {heading}")
        if not body.strip():
            add("error", "empty-document", name, "Document is empty")

        check_document_links(root, name, body, add, counts, anchor_cache)

    # Keep historical evidence out of owner metrics, duplication and status heuristics.
    for name in extras:
        try:
            body = prose(read_document(inside(root, name)))
        except (OSError, UnicodeError, ValueError) as exc:
            add("error", "document-unreadable", name, str(exc))
            continue
        check_document_links(root, name, body, add, counts, anchor_cache)
        link_only.append(name)

    limits = cfg["limits"]
    state = cfg["state"]
    state_text = texts.get(state, "")
    l0_chars = sum(len(texts.get(n, "")) for n in (cfg["protocol"], state))
    if len(state_text) > limits["state_chars"]:
        add("warning", "state-size", state, f"{len(state_text)} chars exceeds review threshold {limits['state_chars']}; inspect diary/detail growth")
    if l0_chars > limits["l0_chars"]:
        add("warning", "l0-size", state, f"L0 contains {l0_chars} chars; review threshold {limits['l0_chars']}")
    dated = re.findall(r"(?m)^\s*(?:[-*] )?\d{4}-\d{2}-\d{2}[^\n]*", prose(state_text))
    if len(dated) >= 5:
        add("warning", "delivery-diary", state, f"{len(dated)} date-led entries; review whether history is accumulating in current state")

    paragraphs = defaultdict(list)
    statuses = defaultdict(lambda: {"pending": [], "done": []})
    for name, text in texts.items():
        body = prose(text)
        for para in re.split(r"\n\s*\n", body):
            normalized = re.sub(r"\s+", " ", para).strip()
            if len(normalized) >= 100:
                paragraphs[normalized].append(name)
        for line_no, line in enumerate(body.splitlines(), 1):
            # Candidate only: an identifier may refer to different environments.
            pending = bool(PENDING.search(line))
            done = bool(DONE.search(PENDING.sub("", line)))
            for subject in set(re.findall(r"`([A-Za-z][A-Za-z0-9_.:-]{2,99})`", line)):
                if pending:
                    statuses[subject]["pending"].append((name, line_no))
                if done:
                    statuses[subject]["done"].append((name, line_no))
    for locations in paragraphs.values():
        if len(locations) > 1:
            add("warning", "repeated-paragraph", locations[0], f"Repeated substantial prose in: {', '.join(locations)}")
    for subject, states in statuses.items():
        if states["pending"] and states["done"]:
            positions = states["pending"] + states["done"]
            if len(set(positions)) > 1:
                add("warning", "status-review", positions[0][0], f"Identifier {subject} occurs with pending and completed language at {positions}; compare subject/environment/evidence, not dates alone", positions[0][1])

    baseline = None
    if baseline_ref:
        if baseline_ref.startswith("-"):
            raise ValueError("baseline ref cannot start with '-'")
        result = git(root, "rev-parse", "--verify", "--end-of-options", baseline_ref + "^{commit}")
        if result.returncode:
            raise ValueError("baseline ref does not resolve to a commit in this repository")
        baseline = result.stdout.decode().strip()
        prefix = git(root, "rev-parse", "--show-prefix").stdout.decode().strip()
        for name, text in texts.items():
            old = git(root, "show", f"{baseline}:{prefix}{Path(name).as_posix()}")
            if old.returncode:
                add("warning", "baseline-file-unavailable", name, "No readable file at baseline; growth not compared")
                continue
            if len(old.stdout) > MAX_BYTES:
                add("warning", "baseline-file-unavailable", name, "Baseline exceeds inspection limit; growth not compared")
                continue
            old_text = old.stdout.decode("utf-8-sig")
            before = len(old_text.replace("\r\n", "\n"))
            growth = len(text) - before
            metrics[name].update(baseline_chars=before, growth_chars=growth)
            if growth > limits["growth_chars"] and growth / max(before, 1) > limits["growth_ratio"]:
                add("warning", "document-growth", name, f"Grew by {growth} chars from {before}; review append-only updates and obsolete claims")

    changes = state_changes(root, state) if since_state else None
    if changes and changes["count"]:
        add("warning", "state-review", state,
            f"{changes['count']} committed non-Markdown paths changed since {changes['commit'][:12]}. "
            "Check relevant entry points and status. This alone does not establish stale documentation. "
            "Sample: " + ", ".join(changes["sample"]))

    errors = sum(f["level"] == "error" for f in findings)
    warnings = sum(f["level"] == "warning" for f in findings)
    return {"mechanical_status": "FAIL" if errors else "PASS", "semantic_status": "NOT_VERIFIED",
            "root": str(root), "inspected_documents": list(texts), "baseline_commit": baseline,
            "link_only_documents": link_only, "links": counts, "since_state": changes,
            "metrics": metrics, "l0_chars": l0_chars, "errors": errors, "warnings": warnings,
            "findings": findings,
            "limitations": "No truth, deployment or platform-discovery verification. Inline links, ATX headings and explicit HTML anchors only; outside-root links are not followed. Heuristics may miss or overflag prose."}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--config", help="project-relative JSON config; not auto-discovered")
    parser.add_argument("--baseline-ref", help="existing Git commit/ref; no fetch or checkout")
    parser.add_argument("--audit-links", metavar="PATH", action="append",
                        help="additional project-relative Markdown file or directory, links only (repeatable)")
    parser.add_argument("--since-state", action="store_true",
                        help="review committed non-Markdown paths since the last state edit (local Git only)")
    parser.add_argument("--json", action="store_true", help="print JSON to stdout; never write a report")
    parser.add_argument("--strict-warnings", action="store_true", help="also exit 1 for review warnings")
    args = parser.parse_args(argv)
    try:
        report = inspect(args.root, args.config, args.baseline_ref,
                         audit_links=args.audit_links, since_state=args.since_state)
    except (ValueError, OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc), "semantic_status": "NOT_VERIFIED"}, ensure_ascii=True))
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        print(f"Mechanical checks: {report['mechanical_status']}; errors={report['errors']}; warnings={report['warnings']}")
        print(f"Coverage: authority={len(report['inspected_documents'])}, "
              f"link-only={len(report['link_only_documents'])}, L0 chars={report['l0_chars']}, "
              f"local links={report['links']['local']}, anchors={report['links']['anchors']}, "
              f"outside unchecked={report['links']['outside']}")
        if report["since_state"]:
            delta = report["since_state"]
            print(f"Committed non-Markdown paths since state {delta['commit'][:12]}: {delta['count']}")
        print("Semantic truth and runtime state: NOT_VERIFIED")
        outside_shown = 0
        for item in report["findings"]:
            if item["code"] == "external-link-unchecked":
                outside_shown += 1
                if outside_shown > 3:
                    continue
            location = item["path"] + (f":{item['line']}" if item["line"] else "")
            print(f"{item['level'].upper()} {item['code']} {location}: {item['message']}")
        if outside_shown > 3:
            print(f"{outside_shown - 3} more outside-root links unchecked. Use --json for all locations.")
        print(report["limitations"])
    return int(bool(report["errors"] or (args.strict_warnings and report["warnings"])))


if __name__ == "__main__":
    sys.exit(main())
