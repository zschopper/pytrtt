"""Test-only frozen entry point; never used by the normal release executable."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import traceback
from pathlib import Path

if __debug__:
    from PySide6.QtCore import qVersion

    from tests.e2e.runner import run
else:
    # Fail before native imports, fixture writes or potentially misleading reports.
    raise RuntimeError("E2E driver requires assertions; rebuild without optimization")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("01-install", "01-restore"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if not getattr(sys, "frozen", False) or sys.platform != "win32":
        parser.error("This entry point requires a frozen Windows test build")
    root.mkdir(parents=True, exist_ok=True)
    marker = root / "packaged-fixture.json"
    if args.stage == "01-install":
        if any(root.iterdir()):
            parser.error("The install-stage fixture directory must be empty")
        marker.write_text(json.dumps({"schema": 1, "root": str(root)}), encoding="utf-8")
    elif not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")) != {
        "schema": 1,
        "root": str(root),
    }:
        parser.error("Restore requires this runner's existing fixture")
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-direct-composition")
    os.environ["PYTRTT_E2E_DEBUG"] = "1"
    report: dict[str, object] = {
        "schema": 1,
        "stage": args.stage,
        "frozen": True,
        "platform": sys.platform,
        "pid": os.getpid(),
        "exe_sha256": sha256(Path(sys.executable)),
        "qt_version": qVersion(),
        "scale": os.environ.get("QT_SCALE_FACTOR", "1"),
        "passed": False,
    }
    try:
        run(args.stage, root)
        report["game_sha256"] = sha256(root / "Steam/steamapps/common/Fixture Game/bigfile.000")
        report["original_sha256"] = sha256(root / "original.bin")
        backups = {
            path.relative_to(root).as_posix(): sha256(path)
            for path in (root / "transactions").rglob("*")
            if path.is_file() and "backups" in path.parts
        }
        if not backups:
            raise ValueError("Missing retained recovery payloads")
        report["backups"] = backups
        snapshot = json.loads((root / "final.json").read_text(encoding="utf-8"))
        report["layout"] = snapshot["layout"]
        if not isinstance(snapshot["layout"], dict) or snapshot["layout"].get("errors") != []:
            raise ValueError("Controls overlap or escape the viewport")
        if args.stage == "01-restore":
            installed = json.loads((root / "01-install.evidence.json").read_text(encoding="utf-8"))
            if backups != installed["backups"]:
                raise ValueError("Recovery payloads changed across restart/restore")
            if report["game_sha256"] != report["original_sha256"]:
                raise ValueError("Restored archive differs from original")
        (root / f"{args.stage}.png").write_bytes((root / "final.png").read_bytes())
        report["passed"] = True
    except Exception:
        report["error"] = traceback.format_exc()
        return 1
    finally:
        (root / f"{args.stage}.evidence.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
