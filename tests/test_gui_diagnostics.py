"""Bounded, opt-in GUI hang diagnostics without loading Qt."""

from pathlib import Path
from typing import TextIO

import pytest

from pytrtt.gui_diagnostics import hang_diagnostics


@pytest.mark.parametrize("platform", ["win32", "linux"])
def test_software_rendering_is_explicit_and_preserves_flags(platform: str) -> None:
    from pytrtt.gui_diagnostics import chromium_flags

    normal = chromium_flags(platform, "--existing", software_rendering=False)
    assert "--disable-gpu" not in normal.split()
    assert "--existing" in normal.split()
    software = chromium_flags(platform, normal, software_rendering=True)
    assert software.split().count("--disable-gpu") == 1
    assert chromium_flags(platform, software, software_rendering=True) == software
    assert ("--disable-direct-composition" in software.split()) == (platform == "win32")


def test_watchdog_is_cancelled_before_its_file_closes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    events: list[str] = []

    def schedule(timeout: int, *, repeat: bool, file: TextIO) -> None:
        assert timeout == 60 and repeat
        assert not file.closed
        events.append("scheduled")

    def cancel() -> None:
        events.append("cancelled")

    monkeypatch.setattr("faulthandler.dump_traceback_later", schedule)
    monkeypatch.setattr("faulthandler.cancel_dump_traceback_later", cancel)
    with pytest.raises(RuntimeError, match="test failure"):
        with hang_diagnostics(tmp_path / "hang.log"):
            events.append("running")
            raise RuntimeError("test failure")
    assert events == ["scheduled", "running", "cancelled"]
    assert "Watchdog armed" in (tmp_path / "hang.log").read_text(encoding="utf-8")


def test_disabled_watchdog_creates_no_files(tmp_path: Path) -> None:
    with hang_diagnostics(None):
        assert list(tmp_path.iterdir()) == []
