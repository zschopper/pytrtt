"""Export available TIGER text variants as a portable, read-only audit reference.

This is a reference corpus, not an installable translation package. It inventories
all installed archive families but only decodes text hashes known to the package.
Language slot numbers are retained without guessing their language names.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pytrtt.archives.contracts import ReadSessionArchive
from pytrtt.composition import create_handler_registry
from pytrtt.formats.reboot_text import _cine_blocks
from pytrtt.packages.translation import parse_translation_document


def sch_records(data: bytes, version: int) -> list[dict[str, object]]:
    """Keep every named SCH language and its own segmentation and timing prefix."""
    lines = data.decode("utf-8").splitlines()
    if lines and lines[0] == "Version 1":
        lines = lines[1:]
    if lines[:2] != ["TextEntry", "line0"]:
        raise ValueError("unsupported SCH header")
    counts: Counter[str] = Counter()
    result: list[dict[str, object]] = []
    for row, line in enumerate(lines[2:]):
        if not line.strip():
            continue
        match = re.fullmatch(r'lang_(\w+) ([0-9\-: ]+) "(.*)" *', line)
        if match is None:
            raise ValueError("malformed SCH language row")
        language, header, text = match.groups()
        segments = text.split("\\") if version == 1 else re.split(r"\\(?=\()", text)
        for segment in segments:
            parsed = re.fullmatch(r"(\([ 0-9:.]+\))?(\[.*?\])?(.*)", segment, re.S)
            if parsed is None:
                raise ValueError("malformed SCH segment")
            result.append(
                {
                    "language": language,
                    "id": counts[language],
                    "row": row,
                    "row_header": header,
                    "prefix": (parsed[1] or "") + (parsed[2] or ""),
                    "text": parsed[3],
                }
            )
            counts[language] += 1
    return result


def records(data: bytes, format_name: str, version: int) -> list[dict[str, object]]:
    """Read all internal subtitle slots or the archive-local interface table."""
    if format_name == "sch":
        return sch_records(data, version)
    if format_name == "cine" and version == 2:
        result: list[dict[str, object]] = []
        for block_id, block in enumerate(_cine_blocks(data)):
            occurrences: Counter[int] = Counter()
            for language, text in block.pairs():
                occurrence = occurrences[language]
                result.append(
                    {
                        "language": f"slot:{language}",
                        "id": block_id * 0x10000 + occurrence,
                        "block": block_id,
                        "occurrence": occurrence,
                        "text": text,
                    }
                )
                occurrences[language] += 1
        return result
    if format_name == "locals":
        handler = create_handler_registry().text_format(format_name, version)
        return [
            {
                "language": "archive-locale",
                "id": entry.entry_id,
                "key": entry.key,
                "text": entry.source,
            }
            for entry in handler.extract(data, 0)
        ]
    raise ValueError(f"unsupported audit text format: {format_name}/{version}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--translation-file", required=True, type=Path)
    parser.add_argument("--game-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    game = args.game_dir.resolve(strict=True)
    output = args.output_dir.resolve()
    if output == game or output.is_relative_to(game):
        parser.error("output must be outside the game directory")
    if output.exists():
        parser.error("output directory must be new")
    package_bytes = args.translation_file.read_bytes()
    document = parse_translation_document(package_bytes.decode("utf-8"))
    runtime = document.runtime
    if runtime is None or runtime.archive.format != "tiger":
        parser.error("requires a record-based TIGER package with runtime settings")
    if document.entry_identity != "record":
        parser.error("translation memories must be bound to records first")
    known: dict[int, tuple[str, str, str, int]] = {}
    for section, resources in (("menu", document.menu), ("subtitles", document.subtitles)):
        for package_resource in resources:
            rule = runtime.rule(package_resource.resource_path, section)
            if rule is None:
                raise ValueError(f"no text rule: {package_resource.resource_path}")
            identity = section, package_resource.resource_path, rule.format, rule.version
            name_hash = int(package_resource.resource_hash, 16)
            if name_hash in known and known[name_hash] != identity:
                raise ValueError(f"conflicting text hash: {package_resource.resource_hash}")
            known[name_hash] = identity
    data_dir = game / runtime.archive.data_subdir
    indexes = sorted(data_dir.glob("*.000.tiger"))
    if not indexes:
        parser.error("no TIGER indexes found")
    output.mkdir(parents=True)
    report: dict[str, object] = {
        "schema": "pytrtt-audit-reference-1",
        "game_id": document.metadata.game_id,
        "build_id": document.metadata.build_id,
        "translation_sha256": hashlib.sha256(package_bytes).hexdigest(),
        "scope": "All installed locale variants of text hashes in the maintained package",
        "source_state": "Unverified; installed translations may affect archive text",
        "all_game_text_coverage_proven": False,
        "alignment": "Candidate only: verify keys, timing, segmentation and layer before use",
        "language_labels": (
            "SCH names are literal; numeric slots and archive locales are not ISO codes"
        ),
        "known_text_hashes": len(known),
        "indexes": [],
        "errors": [],
    }
    index_reports: list[dict[str, object]] = []
    errors: list[dict[str, object]] = []
    record_count = 0
    resource_count = 0
    seen_hashes: set[int] = set()
    registry = create_handler_registry()
    with (output / "all-languages.jsonl").open("x", encoding="utf-8", newline="\n") as stream:
        for index_path in indexes:
            family = index_path.name.removesuffix(".000.tiger")
            settings = replace(
                runtime.archive,
                families=(family,),
                include_overridden=True,
                index_files=() if runtime.archive.version == 3 else ((family, index_path.name),),
            )
            index_report: dict[str, object] = {"file": index_path.name, "text_resources": 0}
            try:
                archive = registry.archive(game, settings)
                session = (
                    archive.read_session()
                    if isinstance(archive, ReadSessionArchive)
                    else nullcontext()
                )
                with session:
                    selected = [r for r in archive.resources() if r.name_hash in known]
                    index_report["indexed_resources"] = len(archive.resources())
                    for resource in selected:
                        section, path, format_name, version = known[resource.name_hash]
                        identity_data: dict[str, object] = {
                            "archive_file": index_path.name,
                            "archive_family": family,
                            "archive_locale": resource.locale,
                            "resource_hash": format(
                                resource.name_hash,
                                "016X" if runtime.archive.version == 5 else "08X",
                            ),
                            "resource_path": path,
                            "section": section,
                            "format": format_name,
                            "format_version": version,
                        }
                        try:
                            data = archive.read(resource)
                            extracted = records(data, format_name, version)
                            identity_data["resource_sha256"] = hashlib.sha256(data).hexdigest()
                            identity_data["records"] = extracted
                            stream.write(json.dumps(identity_data, ensure_ascii=False) + "\n")
                            record_count += len(extracted)
                            resource_count += 1
                            seen_hashes.add(resource.name_hash)
                        except (ValueError, OSError) as exc:
                            errors.append({**identity_data, "error": str(exc)})
                    index_report["text_resources"] = len(selected)
            except (ValueError, OSError) as exc:
                errors.append({"archive_file": index_path.name, "error": str(exc)})
            index_reports.append(index_report)
            print(
                f"{index_path.name}: {index_report['text_resources']} candidate text resources",
                flush=True,
            )
    with (output / "all-languages.jsonl").open("rb") as corpus:
        corpus_digest = hashlib.file_digest(corpus, "sha256").hexdigest()
    report.update(
        {
            "indexes": index_reports,
            "errors": errors,
            "extracted_resources": resource_count,
            "extracted_records": record_count,
            "missing_known_hashes": [f"{h:X}" for h in sorted(set(known) - seen_hashes)],
            "extraction_without_errors": not errors,
            "corpus_sha256": corpus_digest,
        }
    )
    (output / "manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Exported {resource_count} resources / {record_count} records; {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
