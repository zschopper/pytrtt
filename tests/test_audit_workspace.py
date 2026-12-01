"""Standalone review helpers preserve paths and detect missing or changed inputs."""

import hashlib
import json
from pathlib import Path

import pytest

from scripts.audit_workspace import check_document_links, review_diff, verify_inventory


def test_inventory_distinguishes_editable_text_from_reference_inputs(tmp_path: Path) -> None:
    (tmp_path / "translation.json").write_text("new")
    (tmp_path / "reference.json").write_text("source")
    entries = [
        {
            "path": "translation.json",
            "sha256": hashlib.sha256(b"old").hexdigest(),
            "editable": True,
        },
        {
            "path": "reference.json",
            "sha256": hashlib.sha256(b"source").hexdigest(),
            "editable": False,
        },
    ]
    manifest = tmp_path / "inventory.json"
    manifest.write_text(json.dumps({"files": entries}))
    assert len(verify_inventory(tmp_path, manifest, allow_edits=False)) == 1
    assert verify_inventory(tmp_path, manifest, allow_edits=True) == []
    (tmp_path / "reference.json").unlink()
    assert verify_inventory(tmp_path, manifest, allow_edits=True) == ["Missing: reference.json"]


def test_inventory_rejects_paths_outside_bundle(tmp_path: Path) -> None:
    manifest = tmp_path / "inventory.json"
    manifest.write_text(json.dumps({"files": [{"path": "../outside", "editable": True}]}))
    with pytest.raises(ValueError, match="escapes"):
        verify_inventory(tmp_path, manifest, allow_edits=True)


def test_diff_keeps_original_relative_paths_without_git(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline"
    current = tmp_path / "current"
    (baseline / "translations/game").mkdir(parents=True)
    (current / "translations/game").mkdir(parents=True)
    (baseline / "translations/game/hu.json").write_text("old\n")
    (current / "translations/game/hu.json").write_text("new\n")
    result = "".join(review_diff(current, baseline))
    assert "--- a/translations/game/hu.json" in result
    assert "+++ b/translations/game/hu.json" in result
    assert "-old\n+new\n" in result


def test_links_find_unshipped_files_and_ignore_external_bibliography(tmp_path: Path) -> None:
    document = tmp_path / "START.md"
    document.write_text(
        "[missing](docs/missing.md)\n[external](https://example.org/source)\n"
        "[self](START.md#section)\n[other][local]\n\n[local]: docs/also-missing.md\n"
        "```text\n[example](not-a-required-file.md)\n```\n"
    )
    assert check_document_links(tmp_path, document) == [
        "Missing local link: START.md -> docs/missing.md",
        "Missing local link: START.md -> docs/also-missing.md",
    ]
