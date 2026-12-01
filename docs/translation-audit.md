# Translation audits

Audit results are scoped to a game, build and target language. A review of one language does not approve another
translation, and linguistic sign-off is separate from archive restoration, fonts and in-game appearance.

## Shared structure

See the [translation layout](../translations/README.md) for shared source files, language-specific packages,
font assets, provenance and story transcripts. Keep per-game language reports alongside their package.
Keep rules shared by several games under `docs/translation-audit/<language>/`.

An audit should record its source revision and build, coverage, accepted decisions, unresolved questions and
verification limits. Preserve original source text and stable record identities; matching words alone do not
prove a runtime dialogue binding. Do not copy terminology or character-voice decisions from another language
without an explicit review for the new target language.

## Available language workflows

- [Hungarian contextual audit](translation-audit/hu/README.md): workflow, prompt, style, glossary, voices and sources.
- [TR 2013 Hungarian final report](../translations/tomb-raider/hu/audit.md): closed with user acceptance;
  technical runtime-binding caveats remain separate from settled language decisions.

Other target languages can add their own workflow directory and game-specific reports. Do not mark an absent
language audit as complete or describe the Hungarian audit as a language-independent sign-off.

## Tools and checks

`scripts/export_audit_reference.py` exports a read-only multilingual reference corpus using an explicit package
and game path. `scripts/audit_workspace.py` checks portable bundle inventories, diffs and links.
Language-specific workflows document their actual inputs and commands; neither tool authorizes writes to installed games.
