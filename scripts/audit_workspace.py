"""Verify a portable audit snapshot and review text changes without Git.

Uses only the Python standard library. Run from the extracted bundle root.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

DEFAULT_STATE = Path("work/audit/reboot-trilogy")


def contained(root: Path, relative: str) -> Path:
    """Reject absolute and escaping paths, including symlink escapes."""
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"path escapes bundle: {relative}")
    result = (root / candidate).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f"path escapes bundle: {relative}")
    return result


def verify_inventory(root: Path, manifest: Path, *, allow_edits: bool) -> list[str]:
    """Check all inventoried paths; edit permission never permits missing files."""
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        raise ValueError("invalid bundle inventory")
    problems = []
    seen = set()
    for item in data["files"]:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            raise ValueError("invalid inventory entry")
        relative = item["path"]
        if relative in seen:
            raise ValueError(f"duplicate inventory path: {relative}")
        seen.add(relative)
        path = contained(root, relative)
        if not path.is_file():
            problems.append(f"Missing: {relative}")
            continue
        if allow_edits and item.get("editable") is True:
            continue
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != item.get("sha256"):
            problems.append(f"Changed: {relative}")
    documents = data.get("documents", [])
    if not isinstance(documents, list) or any(not isinstance(p, str) for p in documents):
        raise ValueError("invalid document list")
    for relative in documents:
        path = contained(root, relative)
        if path.is_file():
            problems.extend(check_document_links(root, path))
    return problems


def check_document_links(root: Path, document: Path) -> list[str]:
    """Check local inline and reference-style link targets, excluding fenced examples."""
    text = document.read_text(encoding="utf-8")
    text = re.sub(r"^\s*```[^\n]*\n.*?^\s*```[^\n]*$", "", text, flags=re.M | re.S)
    targets = re.findall(r"\]\(([^)]+)\)", text)
    targets += re.findall(r"^\[[^]]+\]:\s*(\S+)", text, re.M)
    problems = []
    for target in targets:
        target = target.strip().strip("<>")
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            continue
        path = (document.parent / unquote(url.path)).resolve()
        if not path.is_relative_to(root.resolve()) or not path.exists():
            relative = document.relative_to(root).as_posix()
            problems.append(f"Missing local link: {relative} -> {target}")
    return problems


def review_diff(root: Path, baseline: Path) -> Iterator[str]:
    """Emit a standard text diff retaining the original package-relative paths."""
    for original in sorted(baseline.rglob("*")):
        if not original.is_file():
            continue
        relative = original.relative_to(baseline).as_posix()
        current = contained(root, relative)
        before = original.read_text(encoding="utf-8").splitlines(keepends=True)
        after = current.read_text(encoding="utf-8").splitlines(keepends=True)
        yield from difflib.unified_diff(before, after, f"a/{relative}", f"b/{relative}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    subcommands = parser.add_subparsers(dest="command", required=True)
    verify = subcommands.add_parser("verify", help="check the included inventory and hashes")
    verify.add_argument("--manifest", type=Path, default=DEFAULT_STATE / "bundle-manifest.json")
    verify.add_argument("--allow-edits", action="store_true")
    diff = subcommands.add_parser("diff", help="compare editable text with the supplied baseline")
    diff.add_argument("--baseline", type=Path, default=DEFAULT_STATE / "baseline")
    diff.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    root = args.root.resolve(strict=True)
    try:
        if args.command == "verify":
            problems = verify_inventory(root, root / args.manifest, allow_edits=args.allow_edits)
            for problem in problems:
                print(problem)
            print(f"Inventory verification: {len(problems)} problems")
            return 1 if problems else 0
        baseline = (root / args.baseline).resolve(strict=True)
        output = (root / args.output).resolve()
        if not output.is_relative_to(root) or output.is_relative_to(baseline):
            raise ValueError("diff output must be inside the bundle and outside the baseline")
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            for line in review_diff(root, baseline):
                stream.write(line)
        print(f"Review diff: {output.relative_to(root)} ({output.stat().st_size} bytes)")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
