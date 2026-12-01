# Documentation

- Git-tracked documents use Git history. Apply any private document backup policy from optional local guidance.
- Use UTF-8, LF, and a final newline. Use one top-level heading, sequential heading levels, blank lines around
  headings/lists/code blocks, language-tagged code fences, and prose lines of at most 120 characters.
  Avoid tabs and trailing spaces; do not artificially wrap tables or code blocks.
- Keep public guidance in English. Do not require private files in published instructions or public checks.
- Distinguish requirements, decisions, proposals, implementation, and verified results. Link technical claims to files
  or exact commits; verify local links and commands, and label commands not actually run.
- Update superseded statements when requirements change. Maintain one local project plan and its decision lists.
- Keep current status concise and distinguish it from dated history. At milestones, consolidate decisions and results
  into the maintained status/todo rather than creating parallel summaries; preserve exact translation source material.
- Read relevant headings and bounded log excerpts instead of repeatedly loading entire historical reports or logs.
  Keep verbose command output in artifact files and report concise results with paths. Deleting a disk file does not
  remove text already included in the conversation; housekeeping complements, not replaces, selective context use.
- Before removing a work document, check references and move any unique accepted decision or evidence to its maintained
  destination. Follow [milestone housekeeping](planning.md#milestone-housekeeping) and the applicable backup policy;
  never lint, rewrite or automatically delete `.backups/` history.
- Run the project Markdown linter after document changes. Do not hide failures by broadly disabling rules.
  Public documents are checked by `bash scripts/check.sh`; check changed private documents explicitly with the same config.
