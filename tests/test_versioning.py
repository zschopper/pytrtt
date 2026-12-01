from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from pytrtt.version import VERSION
from scripts import generate_windows_version
from scripts.generate_windows_version import project_version, version_info


def test_application_version_has_one_project_metadata_source() -> None:
    root = Path(__file__).resolve().parents[1]
    with (root / "pyproject.toml").open("rb") as stream:
        configured = tomllib.load(stream)["project"]["version"]

    assert configured == VERSION == project_version(root) == "0.2.0"


def test_windows_version_resource_uses_four_numeric_components() -> None:
    generated = version_info("2.3.4")

    assert "filevers=(2, 3, 4, 0)" in generated
    assert "prodvers=(2, 3, 4, 0)" in generated
    assert "StringStruct('ProductVersion', '2.3.4')" in generated


def test_generated_metadata_uses_lf_on_every_platform(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "packaging").mkdir()
    (tmp_path / "pytrtt").mkdir()
    monkeypatch.setattr(generate_windows_version, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(generate_windows_version, "project_version", lambda: "2.3.4")
    generate_windows_version.main()
    for name in ("packaging/version-info.txt", "packaging/version.txt", "pytrtt/version.py"):
        raw = (tmp_path / name).read_bytes()
        assert raw.endswith(b"\n")
        assert b"\r" not in raw
    assert (tmp_path / "packaging/version.txt").read_bytes() == b"2.3.4\n"
