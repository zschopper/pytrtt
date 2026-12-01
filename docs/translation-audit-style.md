# Hungarian style rules for the reboot trilogy audit

Use with the [audit prompt](translation-audit-prompt.md), [glossary](translation-audit-glossary.md),
[voice notes](translation-audit-voices.md) and [source register](translation-audit-sources.md).
These are project working rules for Hungarian subtitles and interface text; they do not certify existing translations.

## Order of evidence

Apply explicit user decisions and the game's verified technical constraints. Establish meaning from original game text
and the complete scene. Use accepted terminology decisions, then the working glossary and verified Hungarian spelling
rules. Other localizations provide supporting evidence. Style preferences alone do not justify changing a good line.
Resolve a conflict by documenting the affected records and evidence, rather than silently overriding a user decision.

## Two readings for every connected passage

First compare English and Hungarian in the complete speech and dialogue exchange. Check who acts on whom, negation,
certainty, conditions, timing, locations, relationships and gameplay consequences. Preserve a character's uncertainty
and the information available at that point in the story. Do not import a later revelation into an earlier line.

Then read the Hungarian passage alone. Check case government across subtitle boundaries, agreement, referents,
natural word order, emphasis, connective words and response logic. Recheck the preceding and following speakers.
Return any correction to the original timed records and reread the passage after that split.

```text
de mit hagyunk magunk után?
Csontokat?
Port?
```

The accusative answers belong to the preceding question. A separate subtitle record does not reset Hungarian grammar.
The complete-sentence check is supported by [Microsoft's context guidance][ms-context]; the example is local evidence.

## Hungarian dialogue

Prefer spoken, idiomatic Hungarian. Omit redundant personal pronouns where appropriate, but retain contrast and emphasis.
English word order, articles, possessives and progressive constructions are not templates for Hungarian syntax.
Check literal translations of idioms against the action and intended effect before replacing them.

Keep hesitation, repetition, interruption, panic and loss of composure when they convey character or scene information.
Do not make a distressed character polished or turn every terse line into an elaborate sentence.
Keep intentional prayers, quotations and unfamiliar-language speech distinguishable from ordinary exposition.
Do not introduce phonetic accents, mock dialect, extra profanity or a more familiar register without source evidence.

Humor may need idiomatic adaptation, but preserve its target, intention and relationship effect. For a difficult joke,
record a literal reading, a concise natural option and what each preserves. Log substantial adaptations for review.
The game-localization principle is supported by [Microsoft][ms-games]; the project retains the original story meaning.

## Register and relationships

Resolve tegezés and magázás per speaker pair, direction, scene and story phase. English `you` does not settle this.
Use nearby accepted Hungarian exchanges as evidence, while allowing an earlier translation to be wrong.
Do not treat familiarity, social rank or an inferred personality as proof of one obligatory address form.
Record any change of address and its trigger; audit the replies as well.

Protect differences between Lara's diary, scholarly observations, self-directed survival prompts and live conversation.
Characters can be informal with friends and controlled with opponents. Follow the scene rather than a single global tone.

## Interface and gameplay instructions

Keep labels brief and use sentence case unless the existing display convention requires otherwise.
Do not copy English title capitalization into every Hungarian noun. Distinguish names, captions and ordinary descriptions.
Maintain consistent verbs for the same action, while distinguishing collecting, equipping, crafting, upgrading and using.

For an instruction, verify the required input, object, condition and outcome. Preserve hold/press/release distinctions,
toggle behavior, quantities, costs, ammunition types and whether an action is optional or mandatory.
Do not shorten away a condition or change an instruction into a completed-state message.
Dynamic values and their grammatical roles must be clear; never modify placeholder spelling or order constraints.
If safe Hungarian agreement cannot be expressed, log the limitation and propose a grammatical neutral construction.

## Names and terminology

Use the [glossary](translation-audit-glossary.md) with a referent and context, not as a search-and-replace dictionary.
The same English spelling may identify a person, object, vessel, game mode or ordinary concept.
Include how other languages treat names: retained English form, inflected form, transliteration, localized form,
or unresolved. Compare verified matching records and preserve the language and archive identities used as evidence.

Several languages retaining an English name favors considering retention in Hungarian, but does not settle the decision.
A Hungarian conventional name, transcription practice, the referent's function and an accepted project choice can differ.
Distinguish retaining the English surface form from preserving the original non-English name.
Do not infer pronunciation from English spelling alone when deciding Hungarian suffixes.

For Hungarian spelling, consult [AkH. 12][akh], particularly sections 94–141, 143–201 and 214–222 as relevant.
Foreign-name suffixes usually attach directly, with specific exceptions for spelling and pronunciation; examine the
actual name before choosing a hyphen. The spelling authority does not establish fictional-world naming decisions.
Examples requiring a logged naming decision include `Jamatai` versus `Yamatai` and the personal name `Atlas`.

## Compactness and display

Prefer a shorter natural equivalent when it preserves all information, emphasis and voice. Compare equivalent complete
speech units with the longest verified relevant localization. For short interface labels, assess the actual control.
Keep character count, encoded byte length, glyph width, line count and exposure time distinct.

The audit prompt's approximate 10% length flag is a project triage heuristic, not a sourced technical limit.
Do not import a streaming-service character limit or Xbox layout recommendation as a requirement of these game engines.
Treat clipping, overlaps, illegible glyphs and excessive reading speed as display findings needing actual confirmation.
Do not change timing, font size, layout or game code during a text-only language audit.

## Formatting safeguards

Retain actual newlines and literal backslash-n controls exactly in game translation records. A continuous transcript
can omit their printed representation for reading, while its mapping preserves them in the game data.
Preserve `...`, `....`, `.....`, intentional `…`, timing markers, markup, names, placeholders and meaningful whitespace.
Do not normalize punctuation runs or whitespace globally. A spelling guide's typographic norm does not authorize
overwriting an explicit user decision about subtitle continuation or interruption markers.

Read bracketed sounds and speech labels in context. Translate existing meaningful cues consistently; do not add
speaker names or new sound captions to game text merely because a modern accessibility guide recommends them.
Keep missing accessibility features as separate findings. The [Xbox guidance][xag] concerns both text and game behavior.

## Decision and acceptance checks

For every proposed change, answer: what is wrong, where is the evidence, and why does the replacement improve it?
Use `critical` for meaning that reverses gameplay, plot or a required action, or damages executable text controls;
`major` for other material meaning/grammar/terminology errors; `minor` for local spelling or fluency defects.
Use `preference` for equally valid wording. These are project triage labels, not a formal industry scoring standard.

Accept a correction only after the English–Hungarian comparison, the Hungarian-only reading and the formatting check.
Keep unresolved wording in the findings rather than choosing an unsupported answer. Keep original and revised passages
and the reviewed file hashes. Changes invalidate the corresponding reviewed passage until it is rechecked.
Independent human review and in-game LQA remain distinct from AI-assisted language review and automated validation.

[ms-context]: https://learn.microsoft.com/en-us/minecraft/creator/documents/preparingrawtextforlocalization?view=minecraft-bedrock-stable
[ms-games]: https://learn.microsoft.com/en-us/globalization/localization/localize-games
[akh]: https://helyesiras.mta.hu/helyesiras/default/akh12
[xag]: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/104
