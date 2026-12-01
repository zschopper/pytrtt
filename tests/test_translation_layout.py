"""Language-specific artifacts must stay independent of shared game sources."""

import json
from pathlib import Path

from pytrtt.packages.translation import parse_translation_document
from scripts.package_data import collect_catalog_translation_data

ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS = ROOT / "translations"


def test_catalog_packages_and_fonts_are_scoped_to_their_target_language() -> None:
    catalog = json.loads((ROOT / "pytrtt/resources/gui_games.json").read_text(encoding="utf-8"))
    package_roots = set()
    for game in catalog:
        path = ROOT / game["translation_file"]
        package_roots.add(path.parent)
        document = parse_translation_document(path.read_text(encoding="utf-8"))
        assert path.parent.name == document.metadata.target_language
        for font in document.fonts:
            asset = (path.parent / font.replacement_file).resolve()
            assert asset.is_relative_to(path.parent)
            assert asset.is_file()
    selected = collect_catalog_translation_data(ROOT, ROOT / "pytrtt/resources/gui_games.json")
    assert selected
    assert all(
        any(Path(source).is_relative_to(directory) for directory in package_roots)
        for source, _ in selected
    )


def test_portuguese_and_hungarian_have_separate_package_and_provenance_directories() -> None:
    game = TRANSLATIONS / "tomb-raider-anniversary"
    for language in ("hu", "pt-BR"):
        directory = game / language
        document = parse_translation_document(
            (directory / "translation.json").read_text(encoding="utf-8")
        )
        assert document.metadata.target_language == language
        assert (directory / "provenance.json").is_file()


def test_historical_provenance_locators_resolve_without_rewriting_review_history() -> None:
    provenances = sorted(TRANSLATIONS.glob("*/*/provenance.json"))
    migrated = 0
    for path in provenances:
        evidence = json.loads(path.read_text(encoding="utf-8"))
        layout = evidence.get("repository_layout_20261201")
        if layout is None:
            continue  # New languages need not invent migration history.
        migrated += 1
        for current in layout["artifact_paths"].values():
            assert (path.parent / current).is_file(), (path, current)
    assert migrated >= 12


def test_shared_english_sources_and_language_specific_audit_material_are_separate() -> None:
    for game in ("tomb-raider", "rise-of-the-tomb-raider", "shadow-of-the-tomb-raider"):
        directory = TRANSLATIONS / game
        assert (directory / "en.json").is_file()
        assert (directory / "story-transcript.en.md").is_file()
        assert (directory / "hu/story-transcript.md").is_file()
        assert not (directory / "story-transcript.hu.md").exists()
    assert (TRANSLATIONS / "tomb-raider/hu/audit.md").is_file()
    for name in ("README", "prompt", "style", "glossary", "voices", "sources"):
        assert (ROOT / f"docs/translation-audit/hu/{name}.md").is_file()
