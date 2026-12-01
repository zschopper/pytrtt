# Translation repository layout

Each game has a directory named by its stable `game_id`. Shared English exports and English story transcripts
stay directly in that directory. Target-language material belongs in a language-code directory, for example
`hu` or `pt-BR`; preserve the spelling of the package's `metadata.target_language`.

```text
translations/<game-id>/
  en.json
  story-transcript.en.md
  hu/
    translation.json
    provenance.json
    story-transcript.md
    audit.md
    assets/fonts/
  pt-BR/
    translation.json
    provenance.json
```

Files are optional: do not invent exports, transcripts, fonts or completed audits to fill the structure.
Build-specific packages may use names such as `hu/steam-9573671.json`. Historical memories use explicit names
such as `memory.json`, `source-memory.json` or `subtitles-memory.json`; they are not automatically installable packages.
Source exports retain their original bytes and extraction metadata, even if a historical export specifies a target language.

## Runtime paths and release data

`pytrtt/resources/gui_games.json` selects the package used by the GUI. A language directory does not automatically
add a selectable language to the GUI: interface locale and translation target language are independent.
The current catalog still selects one maintained package per game. Adding another target language does not grant
compatibility with an unverified game build, edition or DLC.

Font `replacement_file` paths are relative to the translation JSON's directory. Keep referenced assets below that
language directory. Developer profiles must point their `asset_root` at the matching language directory.
The release packager follows available catalog packages and their explicitly referenced assets; it must not bundle
other languages, source exports, provenance, transcripts or audit files merely because they share a game directory.

## Audit and provenance

Keep game-and-language-specific results next to the package, for example `tomb-raider/hu/audit.md`.
Shared target-language review rules live in `docs/translation-audit/<language>/`; the common entry point is
[translation audits](../docs/translation-audit.md). Another language may supply its own terminology, style and
character-voice rules without inheriting Hungarian decisions.

The 2026-12-01 migration moved packages, assets and transcripts without changing their bytes. Provenance files retain
their historical evidence and hashes. Their added `repository_layout_20261201.artifact_paths` maps historical names
to current paths relative to that provenance file; `../` may identify a shared English source in the game directory.
Do not rewrite historical hashes or pretend a path-only move is a new linguistic, installation or gameplay verification.

When moving or adding a package, update the catalog, profile asset roots, commands, links and tests together.
Run the layout/package-data checks and the relevant translation regressions before building a new release.
