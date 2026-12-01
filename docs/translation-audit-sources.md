# Source register for the Hungarian audit kit

Checked on 2026-10-28. The rules in [the style guide](translation-audit-style.md) are a project synthesis.
External guidance supports the process; it does not establish Tomb Raider canon, name translations or engine limits.
The user's formatting decisions and verified game data remain explicit project constraints.

## Core process sources

1. [IGDA: Best Practices for Game Localization][igda-best], second draft, 2012-02-01.
   PDF accessed; especially printed pages 17–18 on familiarization, glossaries and characterization.
   Used for a shared terminology/voice baseline and documenting naming reasons. The 2021 URL is a hosting date,
   not evidence of a new edition. Its historical schedules and platform advice are not project requirements.
2. [IGDA: High Quality Localization? Help Loc Help You!][igda-kit], 2021-08-23.
   Content accessed. Used for scene, character, object and gameplay context, plus a place to record questions.
   A localization kit remains useful when a playable build is unavailable.
3. [Microsoft: Localize games][ms-games]. Content accessed.
   Used for natural, genre-appropriate voice and contextual treatment of humor. This does not authorize new plot
   information or unrestricted cultural rewrites in these subtitle translations.
4. [Microsoft/Minecraft: Preparing Raw Text for Localization][ms-context]. Content accessed.
   Used for recording variable roles and complete split sentences. Minecraft's file delimiters and encoding rules
   are excluded; the actual PyTRTT format determines those constraints.
5. [Netflix Games: Internationalization Requirements][netflix]. Content accessed.
   Used for complete grammatical units, variable context and distinguishing text growth from display support.
   Numeric expansion examples are not Hungarian target ratios or Tomb Raider storage limits.

## Display and rechecking

1. [Xbox Accessibility Guideline 104][xag]. Content accessed.
   Used for reviewing the intelligibility of existing speech/sound labels and identifying display concerns.
   Font settings, speaker indicators, line-length recommendations and added captions can require engine changes;
   they are not permission to edit timing, remove meaning or invent new caption records during a text audit.
2. [Game Accessibility Guidelines: Full list][gag]. Content accessed.
   Used as a supplementary checklist for accessible speech and instructions. It covers far more than translation.
   Do not claim that a text-only audit implements its interface and gameplay recommendations.
3. [IGDA: How to Get the Most from LQA][igda-lqa], 2023-05-31.
   Content accessed. Used to separate language editing from in-game checks, and to require rechecking changed text.
   No game-display or independent-human verification is claimed merely because the kit follows the workflow.
4. [Tarjama: The Ultimate Guide For Game Localization][tarjama]. Content accessed; page displays December 2025.
   Retained as a supplementary overview, particularly its context-kit discussion. It is a vendor article and adds
   no overriding project rule; the primary sources above carry the process recommendations.

## Hungarian language authority

[A magyar helyesírás szabályai, 12. kiadás][akh] was accessed directly. Relevant areas include compounds,
capitalization, proper names and foreign-name suffixes. Consult exact numbered rules for a finding and record them.
Its spelling guidance does not determine the meaning of a fictional term or whether its name should be translated.

[Külön vagy egybe?][kulegy] was accessed as a supplementary advisory tool. Its suggestions still need sentence context.

The [Microsoft style-guide index][ms-index] was accessed and lists a Hungarian guide. Its Hungarian PDF link returned
an unsupported-content error in the reading tool. The PDF is **not a verified source for any rule in this kit**.
If obtained later, record its version and inspected sections before adopting language rules. Technical-product voice
must still be assessed for narrative dialogue rather than applied indiscriminately.

## Local evidence and limitations

The glossary links exact package records; voice notes link maintained working transcripts and named chapters.
Their observations and recommendations are labeled separately from approved decisions.
The multilingual corpus manifests retain scope, hashes and unverified installation-source status.
Name-retention results are surface-form observations, not proof of correct semantic alignment or preferred Hungarian.

The offline bundle includes this register and the operational rules derived from the inspected material. Live links
are optional bibliography, not required runtime inputs. It does not redistribute full third-party publications.
If a future decision needs an external fact not recorded in the kit, mark it unresolved until verified; do not claim
that merely possessing the bibliography establishes that fact.

[igda-best]: https://igda-website.s3.us-east-2.amazonaws.com/wp-content/uploads/2021/04/09142137/Best-Practices-for-Game-Localization-v22.pdf
[igda-kit]: https://igda.org/news-archive/high-quality-localization-help-loc-help-you/
[ms-games]: https://learn.microsoft.com/en-us/globalization/localization/localize-games
[ms-context]: https://learn.microsoft.com/en-us/minecraft/creator/documents/preparingrawtextforlocalization?view=minecraft-bedrock-stable
[netflix]: https://partnerhelp.netflixstudios.com/hc/en-us/articles/4411631891859-Netflix-Games-Internationalization-Requirements
[xag]: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/104
[gag]: https://gameaccessibilityguidelines.com/full-list/
[igda-lqa]: https://igda.org/news-archive/how-to-get-the-most-from-lqa-what-it-is-and-best-practices/
[tarjama]: https://tarjama.com/your-ultimate-guidebook-for-game-localization/
[akh]: https://helyesiras.mta.hu/helyesiras/default/akh12
[kulegy]: https://helyesiras.mta.hu/helyesiras/default/kulegy
[ms-index]: https://learn.microsoft.com/en-us/globalization/reference/microsoft-style-guides
