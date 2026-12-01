# TR 2013 contextual Hungarian audit

**Closed with user acceptance on 2026-11-26. Open audit questions: zero.**
Language and scene decisions below are settled. Unproven runtime details remain verification caveats,
not pending audit questions. This sign-off does not claim a new installation or in-game display test.

The TR 2013 language review from `reboot-trilogy-standalone-20261028` was imported on 2026-11-25.
Its baseline is repository commit `7db7e53071a63f40b89865da7b531f12554b7110` (2026-10-28).
The source progress ledger is dated 2026-11-09 and ends with batch `tr2013-239`.

## Imported material

- [Bound Steam 9573671 Hungarian package](../translations/tomb-raider/steam-9573671-hu.json).
- [Hungarian story transcript](../translations/tomb-raider/story-transcript.hu.md), including editorial context notes.
- [English working transcript](../translations/tomb-raider/story-transcript.en.md), including reviewed editorial changes.
- [Contextual glossary and accepted decisions](translation-audit-glossary.md).
- [Import provenance and file hashes](../translations/tomb-raider/provenance.json).

The imported package changed 3,319 interface translations and 869 subtitle translations against the baseline.
All other package fields, including English source text, resource/entry identities, runtime settings and fonts,
are unchanged. The historical `translations/tomb-raider/hu.json` translation memory is retained as historical data.
Rise and Shadow translations are outside this import.

Repository Markdown checks required escaping five angle-bracket stage directions in the English transcript and
continuing three adjacent Hungarian blockquotes. At import, spoken wording was unchanged from the supplied audit.
Provenance records both the supplied transcript hashes and the formatted repository hashes.

The complete private audit evidence was initially transferred to `work/audit/reboot-trilogy/` with its structure:
progress, coverage, findings, terminology decisions, session reports, batch evidence and baseline snapshots.
These Git-ignored working files were authorized for deletion at closure. Final decisions, follow-up record changes,
hashes and the cleanup inventory are retained in maintained provenance. The external source bundle is untouched.

## Historical import coverage and accepted follow-up

The source audit reports that all 19,888 physical records were read: 14,097 interface and 5,791 subtitle records.
Its decision classifications are 15,653 reviewed unchanged, 4,209 corrected and 26 unresolved, with zero pending.
The 4,209 correction classifications are not the same metric as the 4,188 distinct baseline-to-final changes.

At import, these context questions were open:

| Context | Physical records |
| --- | --- |
| Combat | 2 |
| Ripper | 4 |
| Conversion fragments | 4 |
| Scramble | 4 |
| Stalker | 12 |

Follow-up, 2026-11-25: the user approved **embervadász** for the three Stalker titles, applied to all 12 physical
records. See the [accepted glossary decision](translation-audit-glossary.md#accepted-role-name-embervadász).
This closes the naming question; the historical source counts above remain unchanged. Fourteen other physical
record cases and seven transcript bindings were outside this naming decision and were addressed in subsequent
user decisions below. No new in-game display verification is claimed.

At import, seven transcript-to-physical-record bindings were also unresolved. Accepted scene associations and
candidate records are now retained without asserting proven runtime bindings from matching words alone.

The source ledger reports 832 current transcript speech paragraphs: 382 reviewed unchanged, 443 corrected and
7 unresolved. The transcripts include editorial notes that are distinguished from spoken game text.
They remain working transcripts, not a new source of game resource identities.

Follow-up, 2026-11-26: **Ádáz harc** was accepted and applied to the four `Ripper Combat` captions.
The paired instruction remains unchanged. At closure the accepted wording stands, with precise gameplay
identification retained only as a verification caveat. No specific knife or axe mechanic is asserted.

Follow-up, 2026-11-26: the user approved **felkapaszkodás** for the four short `Press {0} to scramble` prompts.
The working package already contained that wording, so acceptance required no further package change.
Exact gameplay occurrence remains unverified; this does not authorize renaming other scramble/dodge prompts.

Follow-up, 2026-11-26: the user approved `->`, followed by a trailing space, for the four standalone
weapon-conversion fragments. The working package already contained it. Exact runtime assembly remains unverified.

Follow-up, 2026-11-26: the user approved retaining the existing translations of Mathias records `7F980B71:0`
and `AC9E7E81:0` without changes. Neither line is added to the transcript. The wording decision is closed;
their exact playback context remains unverified, with absence in the reviewed final fight previously confirmed.

Follow-up, 2026-11-26: a user-supplied screenshot confirms Lara's monastery escape line starts with `Oh shit...`.
The missing prefix was restored in the English and Hungarian working transcripts. Current transcript hashes are
recorded separately in provenance; historical import hashes remain intact. The matching full audio-text candidate
does not by itself prove runtime reuse, so exact physical binding remains unverified.

Follow-up, 2026-11-26: the user confirmed Lara's audible `I can make this jump!` while she jumps onto a swinging
chain-suspended cage to cross to the opposite side. The secondary video does not establish whether the game
displays a subtitle at that occurrence. The speech remains in the working transcript; this is not evidence of runtime reuse
of the earlier elevator resource `BDF30D59:0`.

## Current dialogue-binding follow-up

The seven transcript occurrences now have confirmed speaker classes and scene evidence. The table lists
source-text candidates, not verified runtime bindings. Resource IDs are actual entry IDs, not historical alignment
ordinals. All candidates are in `bigfile_ENGLISH`, archive locale `4294958401`.

| Confirmed occurrence | Exact-text candidate | Unproven reuse from |
| --- | --- | --- |
| Soldier: `What? What the hell?` | `1B5E2799:29294592` | Pilot-death cinematic |
| Soldier: `Hey! What's going on down there?` | `98600C91:0` | Base-infiltration climbing hall |
| Lara: `Oh shit... I've got to get out of here!` | `1310AFBB:0` | Later island-secret combat |
| Lara: `I should have gone with them.` | `B1AC6C47:0` | Elevator scene |
| Lara: `Ahhh! Die, you son of a bitch!` | `11A3F7C0:0` | Epilogue extras |
| Lara: `I can't let anyone else die.` | `41F2244D:2031616` | Grim's death |
| Lara: `I can make this jump!` | `BDF30D59:0` | Elevator scene |

Both soldiers speak at the early combat encounter. The longer candidate `71581C39:0` is not an exact full-text
match for the second soldier. The monastery screenshot confirms the `Oh shit...` prefix, which excludes the shorter
`FA50F0A6:19857408` as a full-utterance match. The helicopter-aftermath and Endurance shout screenshots confirm
Lara's lines. The user places the next line on the Endurance wreck after Alex dies and the jump line at the swinging
chain-suspended cage. Subtitle display at the cage is unknown from the secondary video.

Whitespace-only differences in the matching text do not establish an event-to-audio binding. The separate enemy
cry `Ahhhh... Nooo!` matches `894468C9:0` and must not be combined with Lara's Endurance line.
The reviewed user choices are recorded; no repeated speaker or occurrence question is pending for these seven lines.
Any future technical binding verification requires a parsed event-to-stream reference or direct runtime evidence;
this is outside the closed language audit, not a pending user decision.
The previous private diagnostic searched 409 collections and 1,037 unique embedded resources for candidate hash
bytes without hits or errors. This negative byte scan is not proof of absence and does not decode event bindings.
No game installation was modified and no new gameplay verification was performed.

## Closure and cleanup

The user accepted all 26 formerly open physical-record cases: 24 corrected menu records and two unchanged Mathias
records. Final decision classifications are 15,655 reviewed unchanged and 4,233 corrected, with zero open or pending.
These are audit classifications, not distinct baseline-to-final diff counts. All seven transcript occurrences are
accepted with their speaker/scene evidence; runtime uncertainties above remain caveats, not open audit questions.
The missing monastery prefix was restored in both working transcripts. No unrelated game package was changed.

The user authorized deletion of the local batch snapshots, imported standalone working checkout, reference corpora
and dependency-probe files. Their exact paths, file counts and byte totals are retained in
`audit_closure_20261126.cleanup` in provenance. Final translations, transcripts, glossary, this report, provenance,
tests and reusable audit utilities remain. Game installations, recovery backups, transaction journals and the
external `L:\audit\reboot-trilogy-standalone-20261028` source bundle are not cleanup targets.
Deleted local work files have no retained trash copy; historical source material remains in the external bundle.
Cleanup removed 5,773 files (4,446,411,031 bytes); all four target directories were verified absent.
Closure validation passed 129 targeted tests, Python lint/format checks, public/private Markdown checks and
`git diff --check`. Package and transcript hashes in closure provenance protect the retained final outputs.

## Verification boundary

Import verification compares the package to the exact repository baseline and checks that only translation values
changed. Imported package/transcript hashes are recorded in provenance; regression checks protect those hashes,
the non-translation identity fingerprint, schema readability and record totals.

The import passed 123 targeted package, font, GUI-backend, text-format and document-parser tests, plus the six
audit-tool tests. Python lint/format checks, Markdown checks and `git diff --check` passed.
Comparing numbered placeholders in all 4,188 changed translations found no newly introduced mismatch.
The font regression now accounts for new accented wording in records without historical per-entry overrides:
the package's global and font-specific substitution maps are empty, and original entry flags remain unchanged.

The imported text has not received a new archive installation/restoration cycle or an in-game appearance test.
Existing technical results apply to their tested package revisions. Font appearance, subtitle fit and timing of the
new wording require subsequent checks, separately from language review.
