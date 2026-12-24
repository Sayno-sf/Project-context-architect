"""Check an explicit map of tracked documentation moves against a local Git commit.

Input on stdin: one UTF-8 JSON object mapping old to new project-relative paths.
No writing, Git checkout, project code execution, directory crawl or target reads.
Use check_project_context.py --audit-links separately to verify actual destinations.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from check_project_context import (
    LINK, MAX_AUDIT_BYTES, MAX_AUDIT_FILES, MAX_BYTES, git, inside, redirect,
)
from document_checks import prose

ASSETS = {".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp", ".html", ".pdf"}


def unique_map(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate source path in move map")
    return result


def validate(root, moves):
    if not root.is_dir() or not isinstance(moves, dict) or not 0 < len(moves) <= MAX_AUDIT_FILES:
        raise ValueError("expected a project and a nonempty bounded JSON path map")
    for name in (*moves, *moves.values()):
        if (not isinstance(name, str) or not name or name != posixpath.normpath(name)
                or name == "." or any(c in name for c in "\\:\n\r\0")
                or PurePosixPath(name).suffix.lower() not in ASSETS | {".md"}):
            raise ValueError(f"invalid documentation path: {name!r}")
        rel = Path(name)
        if rel.anchor or ".." in rel.parts or ".git" in (p.casefold() for p in rel.parts):
            raise ValueError(f"unsafe path: {name}")
        entry = root
        for part in rel.parts:
            entry /= part
            if entry.is_symlink() or (entry.exists() and redirect(entry)):
                raise ValueError(f"redirect in move map: {name}")
        inside(root, name)
    paths = {Path(p) for p in (*moves, *moves.values())}
    if len(paths) != len(moves) * 2:
        raise ValueError("expected distinct source and destination paths for one-to-one moves")
    if any(Path(a).suffix.lower() != Path(b).suffix.lower() for a, b in moves.items()):
        raise ValueError("file type changed; review the conversion separately")


def originals(root, ref, moves):
    if not ref or ref.startswith("-"):
        raise ValueError("expected a local baseline commit")
    commit = git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
    if commit.returncode:
        raise ValueError("invalid local Git baseline")
    oid = commit.stdout.decode("ascii").strip()
    prefix = git(root, "rev-parse", "--show-prefix").stdout.decode("utf-8").rstrip("\n")
    if "\n" in prefix or "\r" in prefix:
        raise ValueError("unsupported multiline project path")
    spec = "".join(f"{oid}:{prefix}{p}\n" for p in moves).encode("utf-8")
    check = git(root, "cat-file", "--batch-check", data=spec)
    rows = check.stdout.splitlines()
    if check.returncode or len(rows) != len(moves):
        raise ValueError("cannot inventory baseline blobs")
    sizes = []
    for name, row in zip(moves, rows):
        parts = row.split()
        if len(parts) != 3 or parts[1] != b"blob":
            raise ValueError(f"no tracked baseline file: {name}")
        sizes.append(int(parts[2]))
    if max(sizes) > MAX_BYTES or sum(sizes) > MAX_AUDIT_BYTES:
        raise ValueError("baseline exceeds inspection limits; split or verify large assets separately")
    blobs = git(root, "cat-file", "--batch", data=spec)
    if blobs.returncode:
        raise ValueError("cannot read local baseline blobs")
    result, offset = {}, 0
    for name, size, row in zip(moves, sizes, rows):
        if not blobs.stdout.startswith(row + b"\n", offset):
            raise ValueError(f"inconsistent baseline: {name}")
        start = offset + len(row) + 1
        offset = start + size + 1
        result[name] = blobs.stdout[start:offset-1]
    return oid, result


def targets(name, text, mapping):
    """Compare logical destinations, even when the wrong file would still resolve."""
    result = []
    for line in prose(text).splitlines():
        for match in LINK.finditer(re.sub(r"(\x60+).*?\1", "", line)):
            url = match[1].strip("<>")
            link = urlsplit(url)
            if link.scheme or link.netloc or link.path.startswith("/"):
                result.append(url)
                continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(link.path))) if link.path else name
            result.append((mapping.get(path, path), link.query, unquote(link.fragment)))
    return result


def body(text):
    # Mask only real destinations. Preserve code examples and optional link titles.
    lines = text.splitlines()
    for i, line in enumerate(prose(text).splitlines()):
        if i >= len(lines) or line != lines[i]:
            continue
        visible = re.sub(r"(\x60+).*?\1", lambda m: " " * len(m[0]), line)
        for m in reversed(list(LINK.finditer(visible))):
            lines[i] = lines[i][:m.start(1)] + "<destination>" + lines[i][m.end(1):]
    return "\n".join(lines).strip()


def inspect_moves(root, ref, moves):
    root = root.resolve()
    validate(root, moves)
    oid, before = originals(root, ref, moves)
    findings = []
    total = 0
    for old, new in moves.items():
        def flag(code):
            findings.append({"code": code, "from": old, "to": new})
        if (root / old).exists():
            flag("source-still-present")
        path = root / new
        if not path.is_file():
            flag("missing-destination")
            continue
        size = path.stat().st_size
        total += size
        if size > MAX_BYTES or total > MAX_AUDIT_BYTES:
            raise ValueError("destination exceeds inspection limits")
        data = path.read_bytes()
        if path.suffix.lower() != ".md":
            if data != before[old]:
                flag("asset-changed")
            continue
        a, b = (x.decode("utf-8-sig").replace("\r\n", "\n") for x in (before[old], data))
        original_links = targets(old, a, moves)
        current_links = targets(new, b, {})
        # A historical preamble can add links before the original content.
        if original_links and current_links[-len(original_links):] != original_links:
            flag("link-target-changed")
        expected, actual = body(a), body(b)
        prefix = actual[:-len(expected)] if expected else actual
        if (not expected or not actual.endswith(expected)
                or any(line.strip() and not line.startswith(">") for line in prefix.splitlines())):
            flag("body-review")
    return {"baseline_commit": oid, "mapped": len(moves), "findings": findings,
            "mechanical_status": "REVIEW" if findings else "PASS",
            "semantic_status": "NOT_VERIFIED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--baseline-ref", required=True)
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("move map too large")
        moves = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_map)
        report = inspect_moves(args.root, args.baseline_ref, moves)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc), "semantic_status": "NOT_VERIFIED"}))
        return 2
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return int(bool(report["findings"]))


if __name__ == "__main__":
    sys.exit(main())
