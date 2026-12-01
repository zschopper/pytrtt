# Reboot trilogy glossary and name decisions

This is an observed working baseline, not an approved global replacement list. Entries below were inspected in
maintained Hungarian packages. Use the [style rules](style.md) and retain inflection in context.
The accompanying generated multilingual name inventory records other languages' actual text and matching evidence.

## Evidence and status

TR 2013 closure, 2026-11-26: the user accepted all reviewed choices and closed the language audit.
Earlier provisional labels and unverified gameplay details below are retained as historical reasoning and technical
caveats, not open audit questions. The [final audit report](../../../translations/tomb-raider/hu/audit.md) and
closure provenance supersede earlier pending dispositions for the reviewed TR 2013 records;
other games' entries keep their own statuses.

`observed` means the spelling occurs in a maintained translation. `conflict` means the inspected examples disagree
or a shared spelling identifies different things. `pending` requires a context, naming or language decision.
No observed entry automatically becomes approved. Record accepted decisions and their reasons in the audit ledger;
update this glossary's status and occurrences as decisions are made. Keep rejected alternatives with their reasons.

Record locators below use these aliases, followed by the exact entry ID. The IDs are not array positions.

- `TR`: [Steam 9573671 package](../../../translations/tomb-raider/hu/steam-9573671.json), `menu`, hash `7CD333D3`,
  family `jcontent`, locale `4294906113`, path `pc-w\local\locals.bin`.
- `R`: [Rise 9575745 package](../../../translations/rise-of-the-tomb-raider/hu/translation.json), `menu`, hash `D33DA77A`,
  family `layer00`, locale `4294950913`, path `pcx64-w\local\locals.bin`.
- `S`: [Shadow 11668867 package](../../../translations/shadow-of-the-tomb-raider/hu/translation.json), `menu`,
  hash `331F339BC3DB8E80`, path `pcx64-w\local\locals.bin`; family/locale inherit package runtime.

These are inspected physical examples, not necessarily the final effective patch layer. Verify each additional copy.
Shadow keys and the full resource identity must accompany an applied finding, even where the table abbreviates them.

## Shared mechanics and homonyms

| English / context | Observed Hungarian | Evidence | Status |
| --- | --- | --- | --- |
| Base Camp | Alaptábor | TR:172; R:2672; S:4649 | observed |
| Fast Travel | Gyors utazás | TR:265; R:1988; S:2095 | observed |
| Skill Point | Képességpont | TR:2165; R:3320; S:2851 | observed |
| Salvage, resource | Zsákmány | TR:254; R:2034; S:1674 | observed |
| Rope Arrow | Köteles nyíl | TR:192; R:1751; S:9007 | observed |
| Survival Instincts | Túlélő ösztönök / Túlélő ösztön | TR:191; R:1768; S:842 | conflict |
| GPS Cache | Geoláda / GPS tároló | TR:2378; S:3378 | conflict |
| Survival Cache | Túlélő doboz | R:1677; S:967 | observed |
| Endurance, vessel | Endurance | TR:2609 | observed |
| Endurance, mode | Túlélés | R:3379 | observed |
| Endurance, herb effect | Erőnlét | S:1862 | observed |
| Mountain Temple, region | Hegyi Templom / Hegyi templom | TR:1544; S:3057 | TR accepted at closure; Shadow separate |

`GPS Cache` and `Survival Cache` are separate concepts. Do not unify their names just because both are collectibles.
`Endurance` needs separate glossary entries for the ship, the mode and the effect; context-dependent translations
are expected. Confirm whether an apparent cross-game difference is a real naming conflict or a reused content label.

## TR 2013

| English / referent | Observed Hungarian | Evidence | Status |
| --- | --- | --- | --- |
| Himiko, person | Himiko | TR:2590; user decision 2026-11-08 | user-approved |
| Sun Queen, title | Napkirálynő | TR:2725 | observed |
| Stormguard, group | Vihargárda | TR:2592 | observed |
| Solarii, group | Solarii | TR:1756 | observed |
| Yamatai, place | Jamatai | TR:2846 | accepted at TR closure |
| Trinity, organization | Trinity | TR:3022 | cross-game conflict |

TR's `Trinity` also occurs in `Inbound from freighter Trinity.`: subtitles, hash `C93917E9`, family
`bigfile_ENGLISH`, locale `4294958401`, ID `14483456`. Identify the referent before proposing a faction-name change.
Audit review, 2026-10-29: the rescue call answers the SOS, then identifies Trinity as its departure cargo carrier.
The Hungarian `teherszállító` retains the vehicle name without assigning a ship/aircraft subtype from conflicting
localizations. This call is not evidence for translating the organization name. Both timed records were corrected.

### Accepted spelling: Jamatai

Audit decision, 2026-10-28: retain **Jamatai** for the legendary Japanese kingdom associated with Himiko.
The [Múlt-kor article of 2009-06-03](https://mult-kor.hu/20090603_megtalaltak_a_legendas_japan_kiralyno_sirjat)
already uses the Hungarian form in that same historical context, before the 2013 game.
This establishes earlier Hungarian usage; it is not an official game-localization or spelling-authority ruling.
Together with the existing TR and Rise usage, it supports retaining Jamatai rather than replacing it with Yamatai.

The audited scene is subtitles hash `519BD6BD`, family `patch`, locale `4294967295`,
path `local\localization\movies\sc3snippets.sch`, IDs `3`, `30`, `32`, `34` and `52`.
ID `30` contains the interrupted form `Jama...`; keep its interruption markers and inflection in context.
Other occurrences still require their own scene review. In particular, inspect Shadow `S:2885` for consistency
when auditing that scene; this decision does not authorize a blind trilogy-wide replacement.
English source text and other languages' original name spellings remain unchanged.

### Accepted role name: embervadász

User decision, 2026-11-25: translate the three reviewed TR 2013 `Stalker` titles using **embervadász**:

- `The Stormguard Stalker`: **A Vihargárda embervadásza** (TR:2596).
- `Oni Stalker`: **Oni embervadász** (TR:2723).
- `Soldier: Oni Stalkers`: **Katona: Oni embervadászok** (TR:2980).

Applied to all four physical copies of each title (12 records). French `traqueur`, German `Verfolger` and
Spanish `acechador`, together with the soldier's diary about watching, waiting and disappearing soldiers,
support a predatory pursuit role. The human quarry is contextual, not a literal component of the English name.
Plain `vadász` was rejected to retain the distinction from `Hunter`, especially `Solarii hunters` / `Solarii vadászok`.
The previous `pusztító` and `megfigyelők` forms are superseded only in these reviewed titles.
This lexical decision does not establish a specific combat mechanic or prove that all diary references identify
the same model as the gallery caption. English sources and unrelated Hunter names remain unchanged.

### Accepted label: Ripper Combat

User decision, 2026-11-26: use **Ádáz harc** for `Ripper Combat`, replacing `Metsző támadás`.
Applied to four menu copies: jcontent/patch2 ID 1436, patch ID 1434 and title ID 1432, hash `7CD333D3`,
locale `4294906113`. The paired surrounded-enemies instruction is unchanged.
The wording was accepted at audit closure. The exact gameplay referent is an unverified technical detail,
not an open audit question; do not infer a knife, axe, animation or skill-tree association.

### Accepted short prompt: scramble

User decision, 2026-11-26: use **felkapaszkodás** in the short `Press {0} to scramble` prompt.
The full Hungarian wording is `Nyomd meg a(z) {0} gombot a felkapaszkodáshoz`; preserve the source font markup.
All four copies already contain this wording: jcontent/patch2 ID 2510, patch ID 2508 and title ID 2506,
hash `7CD333D3`, locale `4294906113`.
French, German, Italian, Polish, Czech and traditional Chinese support climbing; other localizations differ.
The wording is approved, but exact gameplay occurrence and animation remain unverified. Do not apply this choice
automatically to other scramble, dodge or wall-scramble records.

### Accepted conversion fragment: arrow

User decision, 2026-11-26: retain `->` followed by a space for the standalone fragment `to` followed by a space.
The trailing space is significant. All four copies already use the arrow: jcontent/patch2 ID 2146,
patch ID 2144 and title ID 2142, hash `7CD333D3`, locale `4294906113`.
The arrow avoids suffix-dependent Hungarian assembly and follows the Spanish fragment's notation.
Exact runtime assembly and in-game display remain unverified; this approves wording only.

## Rise

| English / referent | Observed Hungarian | Evidence | Status |
| --- | --- | --- | --- |
| Divine Source, artifact | Isteni Forrás | R:1242 | observed |
| Prophet, specific title | Próféta | R:4580 | observed |
| Remnant, people | leszármazott / Leszármazottak | R:4542; S:7364 | pending context |
| Deathless, named group | Halhatatlan | R:4238 | pending context |
| Kitezh, city | Kityezs | R:2121; S:2660 | observed |
| Atlas, artifact | Atlasz | R:1172 | observed |
| Atlas, person | Atlas | separate evidence below | cross-game conflict |
| Trinity, organization | Szentháromság | separate evidence below | cross-game conflict |

`Atlas` as a person: subtitles, hash `F60C12BF`, family `layer11`, locale `4294967295`, ID `12`,
path `local\localization\voices\movies\overrides\vo\dlc\650_cm_croft_manor\650_cm_040_atlas\650_cm_040_030_atlas.sch`.
Compare Shadow `S:23766`, key `000_pr_020_the_ghost_020_024_dad_loops_lord_croft_5f6cd55b_c122_4fe6_83b9_42444d894740`:
`Who? Atlas?` / `Ki? Atlasz?`. Keep the person and artifact separate even if a naming decision eventually shares spelling.

Rise `Trinity.` has `Szentháromság Rendje.` at subtitles hash `8780660F`, family `layer12`, locale `4294951937`,
ID `30605312`, and `Szentháromság.` at hash `5F066059`, family `layer10`, locale `4294967295`, ID `0`.
Determine whether the expanded label is justified in its own scene. It is not an automatic synonym replacement.

The Remnant community and the named Deathless must be distinguished from ordinary descendants and immortal beings.
Grammatical number and case follow the sentence, not the glossary headword. Proper-title capitalization needs context.

## Shadow

| English / referent | Observed Hungarian | Evidence | Status |
| --- | --- | --- | --- |
| Silver Box, artifact | Ezüst szelence | S:16259 | observed |
| Silver Box of Ix Chel | Ix Chel Ezüst szelencéje | S:34442 | pending casing |
| Kukulkan | Kukulkán | S:1639 | observed |
| Paititi, city | Paititi | S:6354 | observed |
| Yaaxil, named people | Yaaxil / Yaaxilok | S:1602; S:7952 | pending context |
| Hidden City, Paititi | Rejtett Város | S:3161 | pending referent |
| Cleansing, named event | Megtisztulás | S:2616 | pending referent |
| Mission of San Juan, region | San Juan misszió | S:1473 | pending naming |
| Yamatai, earlier expedition | Yamatai | S:2885 | pending consistency with accepted Jamatai |
| Trinity, organization | Szentháromság | S:1926 | cross-game conflict |

`Hidden City` in Rise can refer to a different city: `R:1214`, `INTO THE HIDDEN CITY`.
`cleansing` also occurs as ordinary purification or weather language: `S:19578` and `S:23411`.
`dagger` is a generic object noun until its specific name or referent is established. Do not rename every dagger after
the central artifact; unrelated relics exist in earlier games.

## How to use multilingual name retention

For each name, record the English name, referent, game/build, exact anchor, localized text, language evidence and
classification: `retained`, `inflected_or_partial`, `transliterated`, `localized` or `unresolved`.
Separate directly observed string equality from a linguistic interpretation. A script can detect exact equality;
it cannot reliably distinguish a translation from a transliteration or identify an inflected name without review.

The companion inventory automatically reports `same_surface`, `surface_present`, `different_surface` or `no_text`.
These are screening results. `different_surface` does not imply a translated name, and `surface_present` does not prove
that a whole compound name was retained. Record language-specific grammatical endings during human review.
Whole-sentence records remain context evidence; absence of the English token is inconclusive.

Compare like-for-like names. Prioritize exact keys, then source-validated IDs in a compatible table. Retain patch and
locale distinctions; do not count copies of one localization as independent language votes.
Unknown language slots remain unknown. Missing locale data is not evidence that a language chose a different name.

A decision record must include proposed Hungarian spelling, other-language evidence, pronunciation/transcription
evidence where relevant, existing Hungarian usage, rejected alternatives and rationale. An accepted spelling does not
authorize rewriting every occurrence until suffixes, capitalization, referent and scene have been reviewed.

## Accepted spelling: Amateraszu

User decision, 2026-10-28: use **Amateraszu**, the Hungarian transcription of the Japanese sun goddess's name.
This refers to the mythological deity mentioned in the gate-side conversation, not a second name for Himiko.
Rábai-Decsi Dóra uses this spelling in *Japán vallásai*, in *Vallások a mai Kelet-Ázsiában*,
Gulyás Csenge and Salát Gergely (eds.), PPKE BTK, 2022, printed page 139.
The citation supports Hungarian usage; the explicit user decision establishes project usage.

Applied to the fully reviewed TR 2013 dialogue resources `A2968A58:0` and `B541E5D4:0`,
family `bigfile_ENGLISH`, locale `4294958401`. French, German and Spanish retain the romanized `Amaterasu`;
those original localizations and the English game source remain unchanged.
The supplied name-retention screening inventory has no entry for this name, so its original corpus was read directly.
The blood-offering record `7AC16982:0` was independently reviewed and corrected in audit group 091.
The four altar captions were independently reviewed and corrected in group 206: jcontent/patch2 ID 2614,
patch ID 2612 and title ID 2610. All identified TR 2013 occurrences now follow the accepted spelling.
No Amateras* match was found in the maintained Rise or Shadow packages.

## Accepted referent spelling: Snowdon

User decision, 2026-10-28: use **Snowdon** in the Hungarian recollection of Lara and Roth's mountain climb.
Applied to TR 2013 subtitles `69098BD9:182910976`, family `bigfile_ENGLISH`, locale `4294958401`,
resource `pc-w\cinstream\supplies.mul`, and its Hungarian transcript paragraph; accusative form `Snowdont`.
The source English says `Snowden`, while the verified French equivalent names `mont Snowdon`.
Official geography supports the Welsh mountain Snowdon / Yr Wyddfa; the fictional referent was inferred,
then explicitly accepted by the user. English game source and working-transcript spelling remain unchanged.
This is a contextual correction for this occurrence, not a global replacement of unrelated names.

## Observed retained venue name: Nine Bells

TR 2013 subtitles `6341FBD3:132579328`, family `bigfile_ENGLISH`, locale `4294958401`:
Lara names the Nine Bells as a former workplace while explaining her wound-dressing experience.
Keep the English proper name; German and Spanish matching speeches also retain it, while French adapts the reference
into night work as a waitress. This does not identify a real-world establishment or authorize a translated venue name.
The Hungarian inessive is `Nine Bellsben`: attach the case ending directly under AkH. 215;
the silent-final-letter exception in 217 does not apply to `Bells`. Source spelling and English remain unchanged.

## Contextual phrase: glasgow-i csók

TR 2013 subtitles `F72B4977:31`, `patch`, locale `4294967295`, `ww2sos_snippets.sch`:
retain the culturally marked expression `glasgow-i csók` in Grim's exaggerated fishing story.
The expression means a headbutt, supported by the complete French/German game speech and Aimee McNair's
University of Strathclyde thesis (2011), printed page 56, which explicitly explains the term.
The Hungarian transcript supplies a separate explanatory note. The Scottish place reference is retained;
Grim's informal words and joke remain, without an invented Hungarian regional accent.
The adjective uses a hyphen under the foreign-name ending conventions in AkH. 217.

## Contextual radio term: international emergency response system

TR 2013 subtitles `D79F6A34`, `radio_sos_station_04.mul`, introduction IDs `0`, `37093376`, `73007104`:
render the system function descriptively as `nemzetközi rádiós segélyhívó rendszer`. The previous
`Nemzetközi Vészfrekvencia` misidentified a response system as a named frequency band. French, German and Spanish
also describe a system. This is a contextual Hungarian translation, not a verified official name of a real service.
The accompanying request describes the caller's situation and location coordinates, not merely medical condition.
Other occurrences require their own contextual review.

In the main `D3AB5DF3` and separately verified `436F523E` demo distress calls, `of the Endurance` identifies
Lara's membership in the ship's company. Use `az Endurance legénységéből` in the reviewed introductions at IDs
`1638400` and `49086464`; she is transmitting from the tower, so `fedélzetéről` adds an incorrect broadcast location.
The ship's proper name and original English remain unchanged. The earlier trailer-review note is historical;
TR 2013 language choices were accepted at closure, without claiming new trailer playback verification.

## Contextual period name: Kofun-kor

TR 2013 subtitles `00165E7F:7012352`, `108_vh_100_002_lara.mul`: retain `Kofun-kor` for the historical
period in Lara's tentative dating of the ruins. French, German and Spanish preserve the Kofun stem in their
period descriptions. Hungarian japanological usage is attested in Lázár Marianna's 2022 study title,
*A Kofun-kor művészete: japán sírépítészet a 3–7. században*, listed by the
[KRE research repository](https://krepozit.kre.hu/items/6de65db8-1955-4305-bcf8-1d9eb06559f5/full).
The public metadata verifies that title; the restricted full paper was not read. This supports existing Hungarian
usage, not a uniquely authoritative spelling rule or independent dating of the game's fictional site.
Other occurrences require their own context; no global case replacement or added historical date was applied.

## Contextual phrase: transferring power in the tomb mural

TR 2013 subtitles `B11BAF38:383451136`, `himikostomb.mul`: use `a hatalom átadása` in Lara's first
interpretation of the successor-selection mural. French `transfert de pouvoir`, German `Macht übertragen` and
Spanish `transfiriendo su poder` corroborate the royal/spiritual authority sense. The Hungarian wording retains
that breadth without explaining the ritual's later-revealed mechanism. Keep the existing `felemelkedési rituálé`
for the following ascension statement; this is not a global replacement of unrelated power or ascent terms.
The opening `egy napkirálynő és a vihargárdája` remains a descriptive initial observation; no global faction-name
case decision was applied. Existing accepted `Himiko`, `Napkirálynő` and `Jamatai` referents remain distinct.

## Accepted person-name spelling: Dmitrij

User decision, 2026-10-29: use **Dmitrij** for the guard addressed as `Dmitri` by Mathias alongside Nikolai.
Applied to TR 2013 subtitles `556823C7:289603584`, family `title_ENGLISH`, locale `4294958401`,
resource `pc-w\cinstream\theone.mul`, and the corresponding Hungarian transcript paragraph.
English, French and German use `Dmitri`; Spanish uses `Dimitri`. The user explicitly chose the Hungarian
`Dmitrij` form following the original name stem; no independent Russian original or pronunciation is claimed.
The later palace scene was reviewed in batch 042: `3E2465EC:471138304`, `471138305` and `471138306`
use the same accepted name, with the corresponding Hungarian transcript paragraph updated. One inflected epilogue
record, `34068A9A:0`, still awaits its own contextual review. Do not globally replace unrelated people or change
the original English/localized reference corpus.

## Reviewed TR 2013 relic catalogue followups

The following terms were checked in complete English–Hungarian relic groups and their own French, German and
Spanish counterparts in audit groups 212–215. These are text-context decisions, not independent object authentication.

| Source term and referent | Hungarian | Exact reviewed evidence |
| --- | --- | --- |
| Marksmanship Badge, shooting qualification | Lövészjelvény | `7CD333D3`, jcontent/patch2 2770, patch 2768, title 2766 |
| alloy, badge material | ötvözet | Same tables: 2771/2769/2771/2767; spoken `FDC51A56:0` |
| tin, Portuguese coin material | ón | Same tables: 2779/2777/2779/2775; distinct from sheet metal, bádog |
| galleon, wreck ship type | galeon | Same tables: 2780/2778/2780/2776; spoken `E78381D3:0`; not galley, gálya |
| gold lacquered, inro finish | aranylakkozású | Same tables: 2843/2841/2843/2839; spoken `01F48A25:0` |
| drinking vessel, ceremonial object | ivóedény | Same tables: 2832–2833/2830–2831/2832–2833/2828–2829 |

Slash-separated table references above use jcontent/patch/patch2/title order, all locale `4294906113`.
The English source, original foreign forms and physical resource identities remain unchanged.
The adopted `Bancsiang` name now also covers the separately reviewed vase title and description in group 214:
jcontent/patch2 2814–2815, patch 2812–2813, title 2810–2811. The description reuses the approved spoken wording.
The adopted `Meidzsi` and `Kubiláj kán` forms were checked in their own coin and figurine contexts in groups 212 and
215.
These updates do not introduce naming changes in Rise or Shadow.

## Himiko base spelling

User decision, 2026-11-08: retain **Himiko** as the base spelling.
Normal Hungarian suffix vowel lengthening remains: **Himikónak**, **Himikóhoz**, **Himikója**.
This supersedes earlier audit notes treating bare Himikó as accepted.

## Hannja mask

User decision, 2026-11-08: use **Hannja-maszk** for the relic **Hannya Mask**.
The approved Hungarian transcription follows the museum-catalogue evidence inspected in the source audit.
The local question file was an intermediate work artifact deleted at user-approved closure; the accepted spelling
remains here, and the original external source bundle was not modified.
