"""Native PowerShell kit checks use fake bytes and never execute application EXEs."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(
    sys.platform != "win32", reason="Native Windows PowerShell required"
)


def invoke(script: str, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "scripts" / script),
            *arguments,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


def make_kit(tmp_path: Path) -> Path:
    release, test = tmp_path / "release.exe", tmp_path / "test.exe"
    release.write_bytes(b"not executable: release fixture")
    test.write_bytes(b"not executable: test fixture")
    kit = tmp_path / "Kit space árvíztűrő"
    result = invoke(
        "prepare-windows-e2e-kit.ps1",
        "-ReleaseExe",
        str(release),
        "-TestExe",
        str(test),
        "-OutputRoot",
        str(kit),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return kit


def test_prepare_kit_pins_files_and_refuses_to_overwrite(tmp_path: Path) -> None:
    kit = make_kit(tmp_path)
    before = {path.name: path.read_bytes() for path in kit.iterdir()}
    hashes = json.loads((kit / "build-hashes.json").read_text(encoding="utf-8-sig"))
    for name, key in (
        ("PyTRTT.exe", "release_sha256"),
        ("PyTRTT-E2E.exe", "test_sha256"),
        ("test-windows-e2e.ps1", "runner_sha256"),
    ):
        assert hashlib.sha256(before[name]).hexdigest() == hashes[key].lower()
    assert (
        before["run-windows-e2e-kit.ps1"] == (ROOT / "scripts/run-windows-e2e-kit.ps1").read_bytes()
    )
    assert "windows-e2e.md" in before
    result = invoke(
        "prepare-windows-e2e-kit.ps1",
        "-ReleaseExe",
        str(tmp_path / "release.exe"),
        "-TestExe",
        str(tmp_path / "test.exe"),
        "-OutputRoot",
        str(kit),
    )
    assert result.returncode != 0
    assert before == {path.name: path.read_bytes() for path in kit.iterdir()}


def test_kit_requires_isolation_confirmations_before_running(tmp_path: Path) -> None:
    kit = make_kit(tmp_path)
    output = tmp_path / "evidence"
    result = invoke(str(kit / "run-windows-e2e-kit.ps1"), "-OutputRoot", str(output))
    assert result.returncode != 0
    assert "Confirm" in result.stderr
    assert not output.exists()


def test_kit_rejects_modified_runner_without_executing_fake_exes(tmp_path: Path) -> None:
    kit = make_kit(tmp_path)
    (kit / "test-windows-e2e.ps1").write_text("throw 'Unexpected execution'", encoding="utf-8")
    output = tmp_path / "evidence"
    result = invoke(
        str(kit / "run-windows-e2e-kit.ps1"), "-OutputRoot", str(output), "-Preliminary"
    )
    assert result.returncode != 0
    assert "runner hash mismatch" in result.stderr
    assert "Unexpected execution" not in result.stderr
    assert not output.exists()
