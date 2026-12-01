"""Portable checks for the Windows acceptance evidence contract."""

import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.windows_e2e_evidence import validate_evidence


def test_frozen_driver_preserves_assertions_without_changing_release_optimization() -> None:
    root = Path(__file__).resolve().parents[1]
    tree = ast.parse((root / "packaging/pytrtt.spec").read_text(encoding="utf-8"))
    analysis = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "Analysis"
    )
    option = next(keyword.value for keyword in analysis.keywords if keyword.arg == "optimize")
    expression = compile(ast.Expression(option), "pytrtt.spec", "eval")
    assert eval(expression, {"e2e_build": True}) == 0
    assert eval(expression, {"e2e_build": False}) == 1


def test_optimized_driver_refuses_to_run_before_loading_qt(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-O", "-m", "tests.e2e.packaged_runner", "01-install", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "E2E driver requires assertions" in result.stderr
    assert not list(tmp_path.iterdir())


def test_missing_windows_evidence_is_not_a_pass(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="summary"):
        validate_evidence(tmp_path)


def test_empty_scale_matrix_is_not_a_pass(tmp_path: Path) -> None:
    (tmp_path / "summary.json").write_text(json.dumps({"schema": 1, "runs": []}))
    with pytest.raises(ValueError):
        validate_evidence(tmp_path)


def evidence(root: Path) -> None:
    """Fabricate verifier inputs only; this does not represent a Windows run."""
    app = root / "Application space árvíztűrő"
    app.mkdir()
    release, test = b"release fixture", b"test fixture"
    (app / "PyTRTT.exe").write_bytes(release)
    (app / "PyTRTT-E2E.exe").write_bytes(test)

    def digest(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    runs = []
    for scale in (100, 125, 150, 200):
        fixture = root / "runs" / str(scale)
        game = fixture / "Steam/steamapps/common/Fixture Game"
        game.mkdir(parents=True)
        (game / "bigfile.000").write_bytes(b"original")
        (fixture / "original.bin").write_bytes(b"original")
        backup = fixture / "transactions/fixture/backups/range.bin"
        backup.parent.mkdir(parents=True)
        backup.write_bytes(b"backup")
        (backup.parent.parent / "journal.json").write_text(json.dumps({"status": "restored"}))
        log = fixture / "user/LOCALAPPDATA/PyTRTT/logs/pytrtt-debug.log"
        log.parent.mkdir(parents=True)
        log.write_text("synthetic verifier fixture")
        for stage in ("01-install", "01-restore"):
            record = {
                "schema": 1,
                "stage": stage,
                "passed": True,
                "frozen": True,
                "pid": scale * 100 + (1 if stage == "01-install" else 2),
                "platform": "win32",
                "exe_sha256": digest(test),
                "scale": str(scale / 100),
                "layout": {
                    "errors": [],
                    "controls": [{"id": "restart"}],
                    "animations_running": False,
                },
                "original_sha256": digest(b"original"),
                "game_sha256": digest(b"changed" if stage == "01-install" else b"original"),
                "backups": {"transactions/fixture/backups/range.bin": digest(b"backup")},
            }
            (fixture / f"{stage}.evidence.json").write_text(json.dumps(record))
            (fixture / f"{stage}.png").write_bytes(b"\x89PNG\r\n\x1a\nverifier-fixture")
        runs.append(
            {
                "scale": scale,
                "directory": f"runs/{scale}",
                "status": "passed",
                "stage_exit_codes": [0, 0],
            }
        )
    (root / "summary.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "platform": "win32",
                "offline_confirmed": True,
                "pythonless_confirmed": True,
                "status": "automated-passed-manual-pending",
                "release": {"sha256": digest(release), "smoke_exit_code": 0},
                "test": {"sha256": digest(test)},
                "runs": runs,
            }
        )
    )


def test_complete_evidence_still_requires_manual_release_review(tmp_path: Path) -> None:
    evidence(tmp_path)
    assert validate_evidence(tmp_path) == {
        "automated": "passed",
        "release_acceptance": "pending-manual-review",
        "scales": [100, 125, 150, 200],
    }


def test_preliminary_run_cannot_claim_clean_pythonless_acceptance(tmp_path: Path) -> None:
    evidence(tmp_path)
    path = tmp_path / "summary.json"
    summary = json.loads(path.read_text())
    summary.update(preliminary=True, pythonless_confirmed=False)
    path.write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="Pythonless confirmation missing"):
        validate_evidence(tmp_path)


@pytest.mark.parametrize("problem", ["backup", "archive", "exe", "layout", "journal", "matrix"])
def test_tampered_or_incomplete_evidence_is_rejected(tmp_path: Path, problem: str) -> None:
    evidence(tmp_path)
    fixture = tmp_path / "runs/100"
    targets = {
        "backup": fixture / "transactions/fixture/backups/range.bin",
        "archive": fixture / "Steam/steamapps/common/Fixture Game/bigfile.000",
        "exe": tmp_path / "Application space árvíztűrő/PyTRTT.exe",
    }
    if problem in targets:
        targets[problem].write_bytes(b"changed")
    elif problem == "layout":
        path = fixture / "01-restore.evidence.json"
        record = json.loads(path.read_text())
        record["layout"]["errors"] = ["Overlap"]
        path.write_text(json.dumps(record))
    elif problem == "journal":
        (fixture / "transactions/fixture/journal.json").write_text('{"status":"applying"}')
    else:
        path = tmp_path / "summary.json"
        summary = json.loads(path.read_text())
        summary["runs"].pop()
        path.write_text(json.dumps(summary))
    with pytest.raises(ValueError):
        validate_evidence(tmp_path)


def test_explicit_preliminary_evidence_checks_the_complete_matrix(tmp_path: Path) -> None:
    evidence(tmp_path)
    path = tmp_path / "summary.json"
    summary = json.loads(path.read_text())
    summary.update(preliminary=True, pythonless_confirmed=False, offline_confirmed=False)
    path.write_text(json.dumps(summary))
    result = validate_evidence(tmp_path, preliminary=True)
    assert result == {
        "automated": "passed",
        "mode": "preliminary",
        "pythonless_acceptance": "not-verified",
        "offline_acceptance": "not-verified",
        "release_acceptance": "pending-manual-review",
        "scales": [100, 125, 150, 200],
    }
    (tmp_path / "runs/200/Steam/steamapps/common/Fixture Game/bigfile.000").write_bytes(b"bad")
    with pytest.raises(ValueError, match="Returned archive hash mismatch"):
        validate_evidence(tmp_path, preliminary=True)


@pytest.mark.parametrize("preliminary,pythonless", [(False, False), (True, True)])
def test_preliminary_verifier_rejects_mislabeled_runs(
    tmp_path: Path, preliminary: bool, pythonless: bool
) -> None:
    evidence(tmp_path)
    path = tmp_path / "summary.json"
    summary = json.loads(path.read_text())
    summary.update(preliminary=preliminary, pythonless_confirmed=pythonless)
    path.write_text(json.dumps(summary))
    with pytest.raises(ValueError):
        validate_evidence(tmp_path, preliminary=True)


def test_strict_verifier_rejects_preliminary_even_with_acceptance_confirmations(
    tmp_path: Path,
) -> None:
    evidence(tmp_path)
    path = tmp_path / "summary.json"
    summary = json.loads(path.read_text())
    summary["preliminary"] = True
    path.write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="Preliminary"):
        validate_evidence(tmp_path)


def test_restart_evidence_requires_a_separate_process(tmp_path: Path) -> None:
    evidence(tmp_path)
    fixture = tmp_path / "runs/100"
    installed = json.loads((fixture / "01-install.evidence.json").read_text())
    path = fixture / "01-restore.evidence.json"
    restored = json.loads(path.read_text())
    restored["pid"] = installed["pid"]
    path.write_text(json.dumps(restored))
    with pytest.raises(ValueError, match="separate processes"):
        validate_evidence(tmp_path)


def test_unsettled_screenshot_is_rejected(tmp_path: Path) -> None:
    evidence(tmp_path)
    path = tmp_path / "runs/125/01-restore.evidence.json"
    record = json.loads(path.read_text())
    record["layout"]["animations_running"] = True
    path.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="animation"):
        validate_evidence(tmp_path)
