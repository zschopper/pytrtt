"""Current draft coverage and immutable source identities must match their evidence."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path

from pytrtt.packages.translation import parse_translation_document

TRANSLATIONS = Path(__file__).resolve().parents[1] / "translations"


def test_tr2013_imported_audit_preserves_package_identity_and_reviewed_files() -> None:
    directory = TRANSLATIONS / "tomb-raider" / "hu"
    evidence = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
        "contextual_language_audit_import_20261125"
    ]
    raw = (directory / "steam-9573671.json").read_bytes()
    latest = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
        "stalker_name_decision_20261125"
    ]
    current = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
        "ripper_name_decision_20261126"
    ]
    closure = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
        "audit_closure_20261126"
    ]
    assert hashlib.sha256(raw).hexdigest() == closure["after_sha256"]
    assert closure["status"] == "closed_user_accepted"
    assert closure["open_audit_questions"] == closure["pending_user_decisions"] == 0
    assert closure["reviewed_unchanged"] + closure["corrected"] == 19888
    assert len(closure["changes_since_import"]) == 24
    assert len(closure["accepted_transcript_candidate_ids"]) == 7
    document = parse_translation_document(raw.decode("utf-8"))
    assert document.metadata.build_id == "9573671"
    assert sum(len(r.entries) for r in document.menu) == evidence["menu_records"] == 14097
    assert sum(len(r.entries) for r in document.subtitles) == evidence["subtitle_records"] == 5791
    data = json.loads(raw)
    for section in ("menu", "subtitles"):
        for resource in data[section]:
            for entry in resource["entries"]:
                entry.pop("translation", None)
    identity = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert (
        hashlib.sha256(identity.encode("utf-8")).hexdigest()
        == (evidence["identity_without_translations_sha256"])
    )
    for name, expected in closure["transcripts"].items():
        current_name = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
            "repository_layout_20261201"
        ]["artifact_paths"][name]
        assert hashlib.sha256((directory / current_name).read_bytes()).hexdigest() == expected
    matches = [e for r in document.menu for e in r.entries if e.source in latest["translations"]]
    assert len(matches) == latest["changed_records"] == 12
    assert all(e.translation == latest["translations"][e.source] for e in matches)
    ripper = [e for r in document.menu for e in r.entries if e.source == "Ripper Combat"]
    assert len(ripper) == current["changed_records"] == 4
    assert all(e.translation == "Ádáz harc" for e in ripper)
    assert current["status"] == "provisional_user_approved"
    scramble = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))[
        "scramble_wording_decision_20261126"
    ]
    prompts = [e for r in document.menu for e in r.entries if e.source == scramble["source"]]
    assert len(prompts) == scramble["physical_records"] == 4
    assert all(e.translation == scramble["translation"] for e in prompts)
    fragments = [e for r in document.menu for e in r.entries if e.source == "to "]
    assert len(fragments) == 4
    assert all(e.translation == "-> " for e in fragments)
    for locator, expected in closure["retained_subtitles"].items():
        resource_hash, entry_id = locator.split(":")
        retained = [
            e
            for r in document.subtitles
            if r.resource_hash == resource_hash
            for e in r.entries
            if e.entry_id == int(entry_id)
        ]
        assert len(retained) == 1
        assert retained[0].translation == expected
    assert evidence["audit_reported_unresolved"] == 26
    assert evidence["unresolved_transcript_bindings"] == 7


def test_rise_preserves_original_source_records() -> None:
    directory = TRANSLATIONS / "rise-of-the-tomb-raider" / "hu"
    source = parse_translation_document((directory.parent / "en.json").read_text(encoding="utf-8"))
    translated = parse_translation_document(
        (directory / "translation.json").read_text(encoding="utf-8")
    )
    assert translated.metadata.build_id == source.metadata.build_id
    for originals, resources in (
        (source.menu, translated.menu),
        (source.subtitles, translated.subtitles),
    ):
        assert len(originals) == len(resources)
        for original, resource in zip(originals, resources, strict=True):
            assert len(original.entries) == len(resource.entries)
            restored = tuple(
                replace(entry, translation=prior.translation)
                for prior, entry in zip(original.entries, resource.entries, strict=True)
            )
            assert replace(resource, entries=restored) == original


def test_shadow_trial_preserves_source_slots_and_keys_from_legacy_export() -> None:
    directory = TRANSLATIONS / "shadow-of-the-tomb-raider-trial" / "hu"
    source = json.loads((directory.parent / "en.json").read_text(encoding="utf-8"))
    document = parse_translation_document(
        (directory / "translation.json").read_text(encoding="utf-8")
    )
    assert document.metadata.build_id == source["metadata"]["build_id"]
    assert len(document.menu) == 1
    resource = document.menu[0]
    assert resource.resource_hash == source["metadata"]["resource_hash"]
    assert document.runtime is not None
    locale = resource.archive_locale
    if locale is None:
        locale = document.runtime.language(document.metadata.source_language).archive_locale
    assert locale == int(source["metadata"]["archive_locale"], 16)
    assert len(resource.entries) == len(source["entries"])
    for entry, prior in zip(resource.entries, source["entries"], strict=True):
        # Empty slots in the historical export use JSON null; the runtime schema uses empty text.
        assert (entry.entry_id, entry.key, entry.source) == (
            prior["id"],
            prior["key"],
            prior["source"] or "",
        )


def test_rise_current_coverage_and_package_hash_match_provenance() -> None:
    directory = TRANSLATIONS / "rise-of-the-tomb-raider" / "hu"
    raw = (directory / "translation.json").read_bytes()
    document = parse_translation_document(raw.decode("utf-8"))
    provenance = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))
    latest = provenance["complete_translation_review_20261027"]
    assert hashlib.sha256(raw).hexdigest() == latest["after_sha256"]
    interface = [entry for resource in document.menu for entry in resource.entries]
    subtitles = [entry for resource in document.subtitles for entry in resource.entries]
    assert len(interface) == 27113
    assert sum(entry.translation is not None for entry in interface) == 27111
    assert all(entry.translation is not None for entry in interface if entry.source.strip())
    assert provenance["french_import_cleanup_20261027"]["cleared_records"] == 730
    assert provenance["subtitle_syria_gameplay_20261027"]["corrected_existing_records"] == 6
    assert (
        provenance["subtitle_syria_cinematics_20261027"]["intentional_unchanged_name_records"] == 12
    )
    assert sum(entry.translation is not None for entry in subtitles) == 28214
    assert (
        sum(entry.translation is None and bool(entry.source.strip()) for entry in subtitles)
        == latest["subtitle_nonblank_missing"]
        == 0
    )
    assert (
        sum(entry.translation is not None for entry in interface + subtitles)
        == provenance["counts"]["translated_entries"]
    )
    assert (
        sum(entry.translation == entry.source and bool(entry.source.strip()) for entry in subtitles)
        == 205
    )


def test_rise_review_is_complete_and_hungarian_uses_real_double_accents() -> None:
    directory = TRANSLATIONS / "rise-of-the-tomb-raider" / "hu"
    document = parse_translation_document(
        (directory / "translation.json").read_text(encoding="utf-8")
    )
    provenance = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))
    review = provenance["complete_translation_review_20261027"]
    assert review["reviewed_logical_import_groups"] == 9552
    assert review["pending_logical_import_groups"] == 0
    for resource in document.menu + document.subtitles:
        for entry in resource.entries:
            if entry.source.strip():
                assert entry.translation is not None
            if entry.translation is not None and not entry.source.startswith("FONT VALIDATION:"):
                assert not set("ôûÔÛ").intersection(entry.translation)
    assert len(document.fonts) == 1
    font = document.fonts[0]
    assert font.resource_hash == "55C5BF5F"
    assert font.embedded_id == 180260
    assert hashlib.sha256((directory / font.replacement_file).read_bytes()).hexdigest() == (
        font.replacement_sha256
    )


def test_rise_named_syria_resources_only_retain_source_equal_names() -> None:
    raw = (TRANSLATIONS / "rise-of-the-tomb-raider" / "hu" / "translation.json").read_text(
        encoding="utf-8"
    )
    document = parse_translation_document(raw)
    names = {
        "Lara:  Ana!",
        "Lara:  Jonah!",
        "Jonah:  Lara!",
        "Jonah, ",
        "Lara:  ... Jonah...?",
        "Jonah:  Lara...",
    }
    entries = [
        entry
        for resource in document.subtitles
        if "100_bp_black_sea_prologue" in resource.resource_path
        for entry in resource.entries
        if entry.source.strip()
    ]
    assert entries
    assert all(entry.translation is not None for entry in entries)
    # Imported captions normalize speaker-prefix spacing and may continue a
    # sentence after a name; these are no longer byte-identical to the source.
    assert not {entry.source for entry in entries if entry.translation == entry.source} - names
    named = [entry for entry in entries if entry.source in names]
    assert {entry.source for entry in named} == names
    for entry in named:
        assert entry.translation is not None
        assert "".join(entry.translation.split()).startswith("".join(entry.source.split()))


def test_rise_syria_import_meaning_corrections_match_english_sources() -> None:
    raw = (TRANSLATIONS / "rise-of-the-tomb-raider" / "hu" / "translation.json").read_text(
        encoding="utf-8"
    )
    document = parse_translation_document(raw)
    corrections = {
        "These people were buried alive.": "Ezeket az embereket élve temették el.",
        "These murals...": "Ezek a falfestmények...",
        "The Prophet's peace...upon his word,": "A Próféta békéje... szavára",
        "...when the drought of a thousand days choked the land,": (
            "...amikor ezer napig tartó aszály fojtogatta a vidéket,"
        ),
    }
    seen = set()
    for resource in document.subtitles:
        if "100_bp_black_sea_prologue\\100_bp_" not in resource.resource_path:
            continue
        for entry in resource.entries:
            if entry.source in corrections:
                assert entry.translation == corrections[entry.source]
                seen.add(entry.source)
    assert seen == corrections.keys()


def test_shadow_trial_updated_package_matches_roundtrip_evidence() -> None:
    directory = TRANSLATIONS / "shadow-of-the-tomb-raider-trial" / "hu"
    raw = (directory / "translation.json").read_bytes()
    document = parse_translation_document(raw.decode("utf-8"))
    provenance = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))
    evidence = provenance["updated_batch_gui_roundtrip_20261026"]
    assert hashlib.sha256(raw).hexdigest() == evidence["package_sha256"]
    entries = [entry for resource in document.menu for entry in resource.entries]
    assert len(entries) == 39345
    assert sum(entry.translation is not None for entry in entries) == 38055
    assert all(entry.translation is not None for entry in entries if entry.source.strip())
    assert evidence["post_restore_installation_enabled"]
    assert evidence["gui_restore_size_sha256_match"]
