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


@pytest.mark.parametrize("code", [0, 7])
def test_process_runner_retains_outputs_and_exit_events(tmp_path: Path, code: int) -> None:
    child = tmp_path / "child.ps1"
    child.write_text(f"Write-Output 'child output'\nexit {code}\n", encoding="utf-8")
    harness = tmp_path / "harness.ps1"
    harness.write_text(
        "$ErrorActionPreference = 'Stop'\n"
        "$root = $PSScriptRoot; $app = $root\n"
        "$tokens = $null; $errors = $null\n"
        "$ast = [System.Management.Automation.Language.Parser]::ParseFile("
        "$args[0], [ref]$tokens, [ref]$errors)\n"
        "if ($errors.Count) { throw 'Runner syntax errors' }\n"
        "$fn = $ast.Find({param($n) "
        "$n -is [System.Management.Automation.Language.FunctionDefinitionAst] "
        "-and $n.Name -eq 'Invoke-TestProcess'}, $true)\n"
        "Invoke-Expression $fn.Extent.Text\n"
        "Invoke-TestProcess (Join-Path $PSHOME 'powershell.exe') "
        "@('-NoProfile','-File', ('\"{0}\"' -f (Join-Path $root 'child.ps1'))) 'fixture/child'\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(harness),
            str(ROOT / "scripts/test-windows-e2e.ps1"),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert (result.returncode == 0) is (code == 0), result.stdout + result.stderr
    logs = tmp_path / "processes"
    events = [
        json.loads(line)
        for line in (logs / "events.jsonl").read_text(encoding="utf-8-sig").splitlines()
    ]
    assert [event["event"] for event in events] == ["started", "exited"]
    assert events[0]["pid"] == events[1]["pid"] > 0
    assert events[1]["code"] == code
    assert events[1]["elapsed_ms"] >= 0
    assert "child output" in (logs / "fixture_child.stdout.log").read_text(encoding="utf-8-sig")
    assert (logs / "fixture_child.stderr.log").is_file()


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


def test_timeout_stops_owned_descendants_but_not_unrelated_process(tmp_path: Path) -> None:
    runner = ROOT / "scripts/test-windows-e2e.ps1"
    assert "TimeoutMilliseconds" in runner.read_text(encoding="utf-8")
    sleeper = tmp_path / "sleeper.ps1"
    sleeper.write_text("Start-Sleep -Seconds 120\n", encoding="utf-8")
    parent = tmp_path / "parent.ps1"
    parent.write_text(
        "$p = Start-Process (Join-Path $PSHOME 'powershell.exe') "
        "-ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File', "
        "('\"{0}\"' -f $args[0])) -PassThru\n"
        "$null = $p.Handle\n"
        "@{parent=$PID; child=$p.Id} | ConvertTo-Json | "
        "Set-Content (Join-Path $PSScriptRoot 'tree.json') -Encoding UTF8\n"
        "Start-Sleep -Seconds 120\n",
        encoding="utf-8",
    )
    harness = tmp_path / "timeout.ps1"
    harness.write_text(
        "$ErrorActionPreference = 'Stop'\n"
        "$root=$PSScriptRoot; $app=$root\n"
        "$tokens=$null; $errors=$null\n"
        "$ast=[System.Management.Automation.Language.Parser]::ParseFile("
        "$args[0], [ref]$tokens, [ref]$errors)\n"
        "$fn=$ast.Find({param($n) "
        "$n -is [System.Management.Automation.Language.FunctionDefinitionAst] "
        "-and $n.Name -eq 'Invoke-TestProcess'}, $true)\n"
        "Invoke-Expression $fn.Extent.Text\n"
        "Invoke-TestProcess (Join-Path $PSHOME 'powershell.exe') "
        "@('-NoProfile','-ExecutionPolicy','Bypass','-File', "
        "('\"{0}\"' -f $args[1]), ('\"{0}\"' -f $args[2])) "
        "'timeout-fixture' -TimeoutMilliseconds 5000\n",
        encoding="utf-8",
    )
    sibling = subprocess.Popen(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(sleeper)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(harness),
                str(runner),
                str(parent),
                str(sleeper),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert result.returncode != 0 and "Timeout:" in result.stderr
        tree = json.loads((tmp_path / "tree.json").read_text(encoding="utf-8-sig"))
        query = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                f"@(Get-Process -Id {tree['parent']},{tree['child']} "
                "-ErrorAction SilentlyContinue).Count",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert query.stdout.strip() == "0", query.stdout + query.stderr
        assert sibling.poll() is None
        events = [
            json.loads(line)
            for line in (tmp_path / "processes/events.jsonl")
            .read_text(encoding="utf-8-sig")
            .splitlines()
        ]
        assert [event["event"] for event in events] == ["started", "timeout", "tree-termination"]
        assert events[-1]["code"] == 0
    finally:
        sibling.terminate()
        sibling.wait(timeout=10)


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
