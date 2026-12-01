"""Audit exports retain language boundaries and exact formatting."""

from scripts.export_audit_reference import sch_records


def test_sch_reference_preserves_all_languages_and_literal_newlines() -> None:
    raw = (
        b"Version 1\nTextEntry\nline0\n"
        b'lang_english 0 "(1)[b0]Bones? \\(2)Dust?\\n"\n'
        b'lang_german 0 "(1)[b0]Knochen? \\(2)Staub?\\n"\n'
    )
    records = sch_records(raw, 3)
    assert [(r["language"], r["id"], r["text"]) for r in records] == [
        ("english", 0, "Bones? "),
        ("english", 1, "Dust?\\n"),
        ("german", 0, "Knochen? "),
        ("german", 1, "Staub?\\n"),
    ]
    assert records[0]["prefix"] == "(1)[b0]"


def test_sch_reference_keeps_different_segmentation_separate() -> None:
    raw = b'TextEntry\nline0\nlang_english 0 "(1)One\\(2)Two"\nlang_french 0 "(1)Un et deux"\n'
    records = sch_records(raw, 3)
    assert len([r for r in records if r["language"] == "english"]) == 2
    assert len([r for r in records if r["language"] == "french"]) == 1
