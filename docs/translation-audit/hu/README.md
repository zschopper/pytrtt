# Final Hungarian translation audit

This kit prepares a resumable, context-based audit of TR 2013, Rise and Shadow, including their Hungarian
story transcripts and every maintained in-game translation record. Its instructions are portable between machines.
The extracted multilingual corpus is private reference data, not an installable translation or binary release asset.

The [TR 2013 final report](../../../translations/tomb-raider/hu/audit.md) records the exact baseline, coverage
and user-accepted closure on 2026-11-26, with zero open audit questions.
Its local working files were deleted at the user's request;
final decisions and verification caveats remain in maintained documentation and provenance.
Rise and Shadow retain their separate review statuses; TR 2013 closure does not close the trilogy audit.

## Files and scope

Paths are relative to `translations/`. Each game keeps `story-transcript.en.md` in its shared directory;
the Hungarian transcript is `hu/story-transcript.md`. English source exports remain shared and byte-preserved.

| Game | Directory | Editable game translation |
| --- | --- | --- |
| TR 2013 | `tomb-raider/` | `hu/steam-9573671.json` |
| Rise | `rise-of-the-tomb-raider/` | `hu/translation.json` |
| Shadow | `shadow-of-the-tomb-raider/` | `hu/translation.json` |

TR's `translations/tomb-raider/hu/memory.json` is historical translation-memory material; use the bound Steam package above.
Check metadata for the actual build rather than assuming these filenames imply compatibility with another edition.
Shadow stores both interface and dialogue text in a keyed `menu` resource. Classify records by their content and keys;
the JSON section alone does not mean that a line is a menu label.

Read [the executable audit prompt](prompt.md) in full before starting language review.
The supporting documents are [Hungarian style rules](style.md),
[the context-based glossary](glossary.md), [character voices](voices.md)
and [checked source notes](sources.md). The multilingual name inventory is generated from the
reference corpus and travels in the private bundle; its surface-form classifications require contextual review.
Repository guidance is in [translation guidelines](../../../ai-guidance/translation/guidelines.md),
[terminology](../../../ai-guidance/translation/terminology.md) and
[QA](../../../ai-guidance/translation/quality-assurance.md).

## Build the multilingual reference

Run from the repository root in the project environment. See [environment setup](../../../ai-guidance/development/environment.md)
for setup on another machine. These Bash commands also work in a configured WSL environment.
Replace game paths with installations of the same edition and build. Output directories must be new and outside games.

```bash
bash scripts/dev.sh run --locked python scripts/export_audit_reference.py \
  --translation-file translations/tomb-raider/hu/steam-9573671.json \
  --game-dir '/path/to/Tomb Raider' \
  --output-dir work/runs/tr2013/9573671/audit-reference

bash scripts/dev.sh run --locked python scripts/export_audit_reference.py \
  --translation-file translations/rise-of-the-tomb-raider/hu/translation.json \
  --game-dir '/path/to/Rise of the Tomb Raider' \
  --output-dir work/runs/rottr/9575745/audit-reference

bash scripts/dev.sh run --locked python scripts/export_audit_reference.py \
  --translation-file translations/shadow-of-the-tomb-raider/hu/translation.json \
  --game-dir '/path/to/Shadow of the Tomb Raider' \
  --output-dir work/runs/sottr/11668867/audit-reference
```

The exporter reads every installed `*.000.tiger` index, retains physical layers and locale variants, and decodes
resources whose hashes occur in the maintained translation package. It exports all embedded CINE v2 language slots,
all named SCH languages and all available archive-local interface tables using the supported parsers.
It never applies a translation or changes game files.

Each output contains:

- `all-languages.jsonl`: one JSON object per physical text resource, with exact language texts and record identities.
- `manifest.json`: package and corpus hashes, game/build labels, index inventory, failures and missing known hashes.

The corpus contains **all available languages in the selected known text resources**, not a proven complete inventory
of every text resource in the game. A language pack absent from the installation cannot be exported. Numeric CINE
slots and archive locale masks are preserved as numbers; verify their language names before using them as evidence.
The manifest's build label comes from the package: compare the actual installation's distributor manifest separately.
Errors give a nonzero exit status while retaining diagnostic outputs. Resolve errors or explicitly mark affected
coverage incomplete; do not silently treat a partial export as complete.

Installed translations can affect extracted text. The exporter marks source state unverified. Compare English records
against the maintained English source export and inspect recovery evidence where available. Label disagreements and
obtain clean source data before relying on a modified locale. Do not restore or modify an installation for this audit.

### Match reference languages safely

Retain game/build, section, resource hash/path, physical archive file/family, locale, record ID and key where present.
Keep CINE block/occurrence, SCH row headers, timing prefixes and per-language segment counts.
Across translated archive files, record IDs are candidates for correspondence, not proof of identical segmentation.
Prefer verified keys for keyed tables; verify neighboring keys and content as well.

SCH can split the same speech differently in different languages. Compare the complete timed speech when segment
counts or prefixes differ. Never zip translated rows by their array position or join them solely by English text.
Keep conflicts between base and patch layers visible until precedence and scene correspondence are established.

## Move the audit to another machine

The standalone archive retains repository-relative paths and includes a text baseline, the supporting documents,
reference corpora, relevant alignment/SRT evidence and standard-library verification/diff tools.
Extract it to a new directory and start with `work/docs/translation-final-audit_hu.md`.
No clone, Git, installed game or network connection is required for the linguistic audit.
The external bibliography is optional: the operational rules are already included in the documents.

When transferring manually rather than using the standalone archive, include the source tree and all supporting
documents, plus the following private files through your own file-transfer method:

- The three reference output directories, including each manifest and JSONL corpus.
- `work/audit/reboot-trilogy/`, containing the progress ledger, findings and terminology decisions once review starts.
- Any local scene-to-record maps and walkthrough SRTs actually used as evidence.
- The generated multilingual name glossary, baseline files and bundle inventory.

The maintained translations and English/Hungarian transcripts are already in the repository. Include font assets only
if package validation needs them; the linguistic audit itself reads text. Preserve local uncommitted changes when moving
work and record the base commit and current file hashes in the ledger.
Game installations and machine-local TOML paths are unnecessary on the receiving machine when references are present.
Keep copyrighted multilingual corpora, walkthrough subtitles and game samples out of Git and binary releases.

The same layout can be overlaid on a local clone at the recorded base commit. Inspect and preserve any existing edits
before overwriting files. The archive records original file paths so translation and transcript changes land in their
usual locations. Use Git there if available; use the included baseline/diff tool in a standalone copy.

Standalone commands, from the extracted root, with Python 3.13 or 3.14:

```bash
python scripts/audit_workspace.py verify
python scripts/audit_workspace.py diff --output work/audit/reboot-trilogy/review.diff
```

The first command verifies the bundle inventory and file hashes. After editing, use `verify --allow-edits` to retain
checks for reference inputs while allowing the declared editable translation/transcript files to change.
The second command writes a readable diff against the included text baseline without requiring Git.
Inside a configured repository, run these Python commands through `bash scripts/dev.sh run --locked` as usual.

## Start and resume

Give the agent this instruction together with the repository and private reference outputs:

```text
Read docs/translation-audit/hu/README.md and docs/translation-audit/hu/prompt.md in full.
Perform the final contextual Hungarian audit for the explicitly requested games.
TR 2013 is closed with user acceptance; do not reopen its settled decisions without a new request.
Use available multilingual reference corpora and the actual working directory supplied for the requested audit.
Apply confirmed corrections directly to the maintained Hungarian packages and story transcripts.
Report progress and unresolved items in Hungarian. Preserve source-significant formatting exactly.
Do not commit, push, install translations or change game files.
```

If references use different directories, list their actual paths in the kickoff message. For a single game, name it
explicitly and leave the other games pending in the ledger. A model's context limit is a reason to checkpoint and resume,
not evidence that the remaining records were reviewed.

Use a capable general model with medium reasoning for normal scene batches; escalate uncertain scenes for a second
review. This is a workflow suggestion, not a claim of comparative model accuracy. Deterministic formatting checks and
length measurements belong in scripts. A passed test suite cannot certify linguistic quality.

## Verification and completion

Before and after each batch, validate that only intended translation values and explicitly recorded transcript edits
changed. Compare control sequences, actual and literal newlines, placeholders, punctuation runs and required whitespace
against the batch baseline. Record any intentional wording-related punctuation change individually.

Run schema and package tests when translation packages change:

```bash
bash scripts/dev.sh run --locked pytest \
  tests/test_maintained_translation_packages.py tests/test_translation_document.py \
  tests/test_translation_comments.py tests/test_package_data.py -q

bash scripts/dev.sh run --locked pymarkdown --config .pymarkdown.json scan \
  docs/translation-audit/hu/README.md docs/translation-audit/hu/prompt.md

git diff --check
```

Provenance hash assertions must follow the repository's current evidence structure. Add a new truthful audit entry with
before/after hashes, coverage and validation; do not rewrite historical verification claims to imply that the new package
has already passed an earlier binary or in-game test. Preserve historical baseline hashes where the structure permits.
Record a relevant provenance/test update explicitly if the current test selects an older entry as the current checksum.

Completion requires accounting for every translation record and transcript paragraph in scope, including unchanged
decisions, uncertain records, repeated occurrences, DLC and optional dialogue. Report language coverage gaps and remaining
length or game-display questions. The result remains AI-assisted proofreading unless independent review actually occurs.
