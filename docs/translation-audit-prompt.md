# Contextual Hungarian audit prompt

Use this document as the working prompt after reading [the audit kit](translation-audit.md).
Communicate findings and progress in Hungarian. Keep repository guidance and code in English.

Read the [Hungarian style rules](translation-audit-style.md), [working glossary](translation-audit-glossary.md),
[character voice notes](translation-audit-voices.md) and [source register](translation-audit-sources.md).
Use the included multilingual name-retention inventory as supporting evidence for name decisions.
Observed spellings, automatically matched names and working voice interpretations are not approved corrections.
The standalone bundle includes the inputs and a baseline/diff tool; Git and a repository clone are optional.

## Objective and authority

Perform the final language audit of the maintained Hungarian translations and Hungarian story transcripts for
Tomb Raider (2013), Rise of the Tomb Raider and Shadow of the Tomb Raider. Compare against their original English,
in the context of the complete speech, dialogue exchange, scene and interface function. Consult the multilingual
game-text references whenever they help resolve ambiguity, phrasing, terminology or reasonable length.

Apply well-supported corrections directly to Hungarian text files. Use Git diffs for review. Keep a resumable record
of decisions and coverage. Do not commit, push, install, restore or change a game installation.
Read repository instructions first and preserve existing user edits and staged changes.

In a standalone copy, use the supplied baseline and `scripts/audit_workspace.py diff` for review instead of Git.
Existing source layouts are retained so the audited files can also be overlaid on a compatible local clone.

## Establish inputs and baseline

1. Identify the exact files, game editions, builds and current Git commit using the audit kit's file table.
2. Record baseline hashes and the starting worktree state. Distinguish this audit's edits from prior changes.
3. Locate English/Hungarian transcripts, bound Hungarian game packages, original English exports, multilingual
   reference manifests, existing terminology and any scene-to-record maps or SRT evidence.
4. Verify reference scope and source state. Missing references, unavailable languages and modified original slots
   remain explicit limitations. Never infer a language's identity from text length or an undocumented slot number.
5. Create or resume `work/audit/reboot-trilogy/coverage.jsonl`, `findings.jsonl` and `decisions.md`.
   Respect repository backup rules if they apply to existing private documents.

Preserve exact source texts in records and findings. Do not abbreviate the strings needed for translation decisions.

## Review connected text

Read each complete scene before editing its individual records. Start with a whole paragraph, speech or exchange;
expand to earlier/later scenes when a pronoun, reference, revelation or character intention requires it.
A fixed three-line window is not sufficient when the grammatical dependency extends beyond it.

Reconstruct subtitle continuations in a temporary reading view. Resolve case, number, gender, tense, negation,
question/answer relations, subordinate clauses, references and speaker intent across subtitle boundaries.
Return the improved Hungarian wording to the original record boundaries, retaining timing and formatting controls.
If a natural correction requires words to move between timed records, assess both records together and record the change.

Mandatory regression example from Rise:

```text
We age, we decay, we die...
but what do we leave behind?
Bones?
Dust?

Megöregszünk, elsorvadunk, meghalunk...
de mit hagyunk magunk után?
Csontokat?
Port?
```

The Hungarian question requires accusative answers. Changing them to `Csontok? Por?` loses the grammatical connection.
A short standalone English noun is not evidence that Hungarian should use a standalone nominative form.

The game package includes content absent from the story transcript. Review interface, collectibles, documents,
optional dialogue, NPC chatter, taunts, combat calls, multiplayer and DLC separately where present. Keep these records
in the game package; story-transcript inclusion follows the transcript's established narrative scope.
Resource order, IDs and filename sorting do not by themselves establish story chronology.

For interface text, read the related menu group, action, selected option, item description and controller prompt.
Distinguish an action from a state, a toggle from a command, and a setting name from its explanation.

## Language and story requirements

Preserve meaning, information, intention, tone and character voice. Correct mistranslations, omissions, additions,
contradictions, unnatural Hungarian, spelling, agreement and inconsistent register only when supported by context.
Avoid cosmetic rewrites of already good subtitles. Keep speech readable and interface labels concise.

Check names, factions, artifacts, places, mythology and mechanics against established project usage and story context.
Record decisions with evidence and affected identities. A previously used spelling is evidence to examine, not automatic
proof of correctness. Do not introduce a trilogy-wide name change without inspecting its occurrences in all three games.
Keep source proper nouns distinguishable from descriptive phrases, titles and common nouns.

Use the English source and verified scene context as the primary meaning evidence. Other official game localizations
can resolve ambiguity but can also contain errors, different segmentation or adaptations. Do not choose wording by
majority vote. Document disagreements that affect the decision. Automated YouTube subtitles are supporting evidence
for order and audible delivery; they cannot override verified game text solely because they omit a line.

For a name decision, inspect whether other localizations retain the English form, inflect it, transliterate it or use
a localized name. Record the matching evidence, language identity and alternatives in the glossary decision.
Surface equality is mechanically detectable; translated versus transliterated forms require linguistic review.
Repeated patch copies are not separate language votes, and retention by several languages is not a mandatory rule
for Hungarian. Consider the original name, established Hungarian spelling, referent and explicit user decisions.

## Subtitle and interface length

Aim for compact, idiomatic Hungarian suited to reading during play, without dropping information or changing meaning.
For each length concern, compare the complete equivalent text unit across languages, after verifying correspondence.
Exclude control codes from visible-length measurements while preserving them in the underlying strings.

Record English length, Hungarian length and the longest available verified localized equivalent. Use the longest
localized equivalent as a practical comparison, not a hard storage limit or proof that text fits a particular screen.
Different scripts, font metrics, button glyphs, line breaks and subtitle durations affect actual readability.
An unusually long translation in another language is not a license to pad Hungarian.

Flag Hungarian exceeding the longest relevant reference by more than approximately 10% for human inspection;
this is a review heuristic, not an automatic rejection or shortening rule. Inspect very short labels manually because
ratios are unstable. If only English is available, record that limitation and assess natural length in context.
Do not truncate a translation, invent an abbreviation or remove a clause just to satisfy a character-count threshold.
If timing is trustworthy, record duration and reading-speed concerns; do not invent a universal accepted speed.

## Preserve game formatting

Preserve source text, keys, record IDs, resource identities, metadata, translator comments, placeholders, markup,
timing/speaker controls, deliberate whitespace and character-substitution flags.
The editable package should store correct Hungarian Unicode.

Distinguish these three things:

- A real newline inside a parsed JSON string, serialized as `\n`.
- Literal backslash plus `n` inside the string, serialized as `\\n`.
- A Markdown paragraph break used for reading the story transcript.

Both kinds of game newline can be intentional controls. Preserve them according to the original record and parser.
Removing a visible escape from the reading transcript does not authorize removing it from the game translation.
Do not normalize runs such as `...`, `....` or `.....` in interrupted/unfinished speech. Keep their existing form
and record boundaries. Preserve deliberate `…` as well. Do not run global punctuation or whitespace replacements.
If a control appears wrong, report it separately with source and parser evidence before proposing a repair.

## Keep transcripts and packages consistent

Map transcript speech to game records with exact game/build, section, resource hash/path, family/locale, ID and key.
Use an existing trustworthy mapping where available. Source text alone is not a unique identity.
Confirm adjacent speech, segmentation, speaker and scene when resolving an ambiguous match.

Apply a confirmed correction to the mapped game occurrence and the corresponding Hungarian transcript speech.
Inspect repeated physical copies in their own context before propagating a correction. Share a decision between
verified identical copies; record all covered identities. Identical English in another scene still requires review.
Keep transcript-only speaker labels, headings and narrative ordering separate from game translation fields.
Do not invent speakers or insert excluded taunts into the story transcript.

Treat stylistic deviations between transcript and package as a finding until reconciled or explicitly justified.
If a transcript sentence combines several game records, preserve the mapping to every contributing record.
If a game correction concerns content outside the transcript's scope, note that no transcript change is required.

## Batches, findings and durable coverage

Audit one scene or coherent interface group at a time. Checkpoint each completed batch with exact identities and hashes.
Use the following coverage states: `pending`, `reviewed_unchanged`, `corrected`, `unresolved`.
Record a physical record identity, scene/group and reviewed file hash for every decision. Record transcript paragraphs
with a stable scene label and text hash plus their mapped game identities. Do not rely solely on line numbers.
An edit to previously reviewed text invalidates its reviewed hash and requires rechecking the connected speech.

For each finding retain:

- Game/build, scene or interface group, section, resource hash/path, family/locale, entry ID/key and transcript anchor.
- Exact English source, Hungarian before/after and enough neighboring speech to demonstrate the issue.
- Category: meaning, grammar, terminology, voice, omission/addition, length, formatting or alignment.
- Reason, evidence, consulted language identities, confidence and whether applied or unresolved.
- Relevant original/localized visible lengths, timing and display limitations when length is the concern.

Do not fill the ledger with invented reviewed entries or infer coverage from the number of changed strings.
At session boundaries, state the last completed scene/group and the next pending group for every game.
Retain unresolved alternatives with the evidence needed to decide later; do not silently guess.

## Validation and final handoff

Read each corrected connected passage again after applying changes. Check both meaning and Hungarian grammar across
record boundaries. Review the diff, verify exact controls/identifiers and run the audit kit's relevant checks.
Update current provenance truthfully without converting historical tests into claims about new output.
Never call AI review independent proofreading or claim in-game readability without a game check.

Use two explicit language passes: English–Hungarian meaning comparison, then a Hungarian-only connected reading.
Categorize substantive errors separately from equivalent stylistic preferences using the style guide's triage labels.
Do not apply a correction solely to make the change count larger or the dialogue fit a generic personality profile.

Report separate coverage for each game's transcript, interface, narrative subtitles and additional dialogue/DLC.
Give counts of reviewed unchanged, corrected, unresolved and pending physical records and mapped transcript paragraphs.
List missing language packs, unresolved alignment, suspect source slots and remaining display concerns.
Link the edited files, findings and coverage ledger. Keep the work reviewable as a Git diff; commit/push only on request.
The audit is complete only when all in-scope records and transcript paragraphs have a real review decision and all
unresolved items are either resolved or explicitly handed back as remaining limitations.
