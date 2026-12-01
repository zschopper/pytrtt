"""Documented E2E cases exercised through the real rendered wizard."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.gui_e2e


@pytest.mark.parametrize(
    "case",
    [
        "01",
        "02",
        "02-zero",
        "02-manual",
        "02-multiple",
        "03-installed-build",
        "04-unreadable",
        "03-build",
        "03-missing",
        "03-corrupt",
        "03-source",
        "04",
        "05-missing",
        "05-corrupt",
        "05-foreign",
        "05-archive",
        "05-backup",
        "06",
        "07-exit",
        "07-rollback-failure",
        "07-stale",
        "07-duplicate",
        "08",
        "08-keyboard",
        "zoom",
    ],
)
def test_gui_case(tmp_path: Path, case: str) -> None:
    root = tmp_path / f"E2E {case} árvíztűrő"
    root.mkdir()
    env = os.environ.copy()
    env["PYTHONFAULTHANDLER"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if sys.platform.startswith("linux"):
        env.setdefault("QT_QPA_PLATFORM", "offscreen")
        env.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --no-sandbox")
    stages = {
        "01": ("01-install", "01-restore"),
        "06": ("06-crash", "06-recover"),
    }.get(case, (case,))
    recovery_payloads: dict[Path, bytes] = {}
    with (root / "process.log").open("w", encoding="utf-8") as log:
        for stage in stages:
            result = subprocess.run(
                [sys.executable, "-m", "tests.e2e.runner", stage, str(root)],
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=120,
                check=False,
            )
            log.flush()
            expected = 86 if stage == "06-crash" else 0
            assert result.returncode == expected, (root / "process.log").read_text(encoding="utf-8")
            if stage in {"01-install", "01-restore"}:
                snapshot = json.loads((root / "final.json").read_text(encoding="utf-8"))
                assert snapshot["layout"]["errors"] == [], snapshot["layout"]
                assert snapshot["layout"]["animations_running"] is False
            if stage == "01-install":
                recovery_payloads = {
                    path: path.read_bytes()
                    for path in (root / "transactions").rglob("*")
                    if path.is_file() and "backups" in path.parts
                }
                assert recovery_payloads
            if stage == "01-restore":
                assert all(path.read_bytes() == value for path, value in recovery_payloads.items())
            if stage == "06-crash":
                marker = json.loads((root / "commit-reached.json").read_text(encoding="utf-8"))
                assert marker["bytes_changed"] is True
                journals = list((root / "transactions").rglob("journal.json"))
                assert len(journals) == 1
                assert json.loads(journals[0].read_text(encoding="utf-8"))["status"] == "applying"
    assert json.loads((root / "result.json").read_text(encoding="utf-8"))["passed"] is True
    assert (root / "final.png").is_file()
    if case in {"07-exit", "07-rollback-failure"}:
        snapshot = json.loads((root / "final.json").read_text(encoding="utf-8"))
        assert snapshot["window_visible"] is (case == "07-rollback-failure")


def test_smoke_disposes_window_and_application_before_interpreter_shutdown(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["LOCALAPPDATA"] = str(tmp_path / "user")
    env["XDG_STATE_HOME"] = str(tmp_path / "state")
    env["XDG_CONFIG_HOME"] = str(tmp_path / "config")
    if sys.platform.startswith("linux"):
        env.setdefault("QT_QPA_PLATFORM", "offscreen")
        env.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --no-sandbox")
    command = (
        "from pytrtt.qt_gui import main; "
        "from PySide6.QtWidgets import QApplication; "
        "code = main(['--smoke-test', '--debug-log']); "
        "assert code == 0; "
        "assert QApplication.instance() is None, "
        "'QApplication survived main and was left to interpreter shutdown'"
    )
    with (tmp_path / "smoke-process.log").open("w", encoding="utf-8") as log:
        result = subprocess.run(
            [sys.executable, "-c", command],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=60,
            check=False,
        )
    assert result.returncode == 0, (tmp_path / "smoke-process.log").read_text(encoding="utf-8")
    output = (tmp_path / "smoke-process.log").read_text(encoding="utf-8")
    markers = [
        "Creating QApplication",
        "Creating translation window",
        "Frontend ready",
        "Smoke exit requested: code=0",
        "Qt about to quit",
        "Qt event loop finished: code=0",
        "Disposing window and WebEngine page",
        "Window disposal finished; returning code=0",
        "Disposing QApplication",
        "QApplication disposal finished",
    ]
    positions = [output.index(marker) for marker in markers]
    assert positions == sorted(positions), output
