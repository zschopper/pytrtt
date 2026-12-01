"""Validate returned Windows E2E evidence without executing its contents."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import cast


def _object(path: Path) -> dict[str, object]:
    try:
        value: object = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        raise ValueError(f"Missing or invalid JSON: {path.name}") from error
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path.name}")
    return cast(dict[str, object], value)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_evidence(root: Path, *, preliminary: bool = False) -> dict[str, object]:
    """Reject incomplete reports; automated success never implies release acceptance."""
    root = root.resolve()
    summary = _object(root / "summary.json")
    _require(summary.get("schema") == 1, "Unsupported summary schema")
    _require(summary.get("platform") == "win32", "Native Windows evidence required")
    if preliminary:
        _require(summary.get("preliminary") is True, "Explicit preliminary run required")
        _require(
            summary.get("pythonless_confirmed") is False,
            "Preliminary run must not claim Pythonless acceptance",
        )
    else:
        _require(summary.get("offline_confirmed") is True, "Offline confirmation missing")
        _require(summary.get("pythonless_confirmed") is True, "Pythonless confirmation missing")
        _require(summary.get("preliminary") is not True, "Preliminary run is not acceptance")
    _require(summary.get("status") == "automated-passed-manual-pending", "Run did not complete")
    app = root / "Application space árvíztűrő"
    hashes: dict[str, str] = {}
    for kind, filename in (("release", "PyTRTT.exe"), ("test", "PyTRTT-E2E.exe")):
        item = summary.get(kind)
        _require(isinstance(item, dict), f"Missing {kind} build identity")
        assert isinstance(item, dict)
        actual = _file_hash(app / filename)
        _require(item.get("sha256") == actual, f"{kind} EXE hash mismatch")
        hashes[kind] = actual
        if kind == "release":
            _require(item.get("smoke_exit_code") == 0, "Release smoke failed")
    _require(hashes["release"] != hashes["test"], "Release and test artifact must be distinct")
    runs = summary.get("runs")
    _require(isinstance(runs, list) and len(runs) == 4, "Missing four-scale matrix")
    assert isinstance(runs, list)
    seen: set[int] = set()
    for run in runs:
        _require(isinstance(run, dict), "Invalid scale record")
        assert isinstance(run, dict)
        scale = run.get("scale")
        _require(type(scale) is int and scale in {100, 125, 150, 200}, "Invalid scale")
        assert isinstance(scale, int)
        _require(scale not in seen, "Duplicate scale")
        seen.add(scale)
        _require(run.get("directory") == f"runs/{scale}", "Invalid fixture directory")
        _require(run.get("status") == "passed", "Scale case failed")
        _require(run.get("stage_exit_codes") == [0, 0], "Stage exit failure")
        fixture = root / "runs" / str(scale)
        stages = [
            _object(fixture / f"{stage}.evidence.json") for stage in ("01-install", "01-restore")
        ]
        for stage, record in zip(("01-install", "01-restore"), stages, strict=True):
            _require(record.get("passed") is True and record.get("stage") == stage, "Stage failure")
            _require(record.get("schema") == 1, "Unsupported stage schema")
            _require(
                record.get("frozen") is True and record.get("platform") == "win32",
                "Not a frozen Windows run",
            )
            _require(record.get("exe_sha256") == hashes["test"], "Stage used another EXE")
            _require(float(str(record.get("scale"))) == scale / 100, "Wrong requested scale")
            screenshot = fixture / f"{stage}.png"
            _require(
                screenshot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), "Missing PNG screenshot"
            )
            layout = record.get("layout")
            _require(isinstance(layout, dict), "Missing layout evidence")
            assert isinstance(layout, dict)
            _require(layout.get("animations_running") is False, "Unsettled screenshot animation")
            _require(layout.get("errors") == [], "Controls overlap or escape the viewport")
            _require(bool(layout.get("controls")), "No visible controls were checked")
        installed, restored = stages
        _require(
            all(type(record.get("pid")) is int and int(str(record["pid"])) > 0 for record in stages)
            and installed["pid"] != restored["pid"],
            "Install and restore require separate processes",
        )
        _require(
            installed.get("game_sha256") != installed.get("original_sha256"),
            "Install did not change archive",
        )
        _require(
            restored.get("game_sha256") == restored.get("original_sha256"), "Restore bytes differ"
        )
        _require(
            installed.get("backups") == restored.get("backups") and bool(restored.get("backups")),
            "Backups changed",
        )
        archive = fixture / "Steam/steamapps/common/Fixture Game/bigfile.000"
        _require(
            _file_hash(archive) == restored.get("original_sha256"), "Returned archive hash mismatch"
        )
        _require(
            _file_hash(fixture / "original.bin") == restored.get("original_sha256"),
            "Original snapshot hash mismatch",
        )
        backup_map = restored.get("backups")
        assert isinstance(backup_map, dict)
        for relative, expected in backup_map.items():
            path = (fixture / relative).resolve()
            _require(path.is_relative_to(fixture.resolve()), "Unsafe backup path")
            _require(_file_hash(path) == expected, "Returned backup hash mismatch")
        _require(
            (fixture / "user/LOCALAPPDATA/PyTRTT/logs/pytrtt-debug.log").is_file(),
            "Missing debug log",
        )
        journals = list((fixture / "transactions").rglob("journal.json"))
        _require(bool(journals), "Missing recovery journal")
        _require(
            all(_object(path).get("status") == "restored" for path in journals),
            "Journal not restored",
        )
    result: dict[str, object] = {
        "automated": "passed",
        "release_acceptance": "pending-manual-review",
        "scales": sorted(seen),
    }
    if preliminary:
        result.update(
            mode="preliminary",
            pythonless_acceptance="not-verified",
            offline_acceptance="not-verified",
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--preliminary",
        action="store_true",
        help="Validate workflow only, never Pythonless acceptance",
    )
    args = parser.parse_args()
    try:
        print(json.dumps(validate_evidence(args.root, preliminary=args.preliminary), indent=2))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Evidence rejected: {error}\n")


if __name__ == "__main__":
    main()
