# Project Planning

- Use the project plan selected by optional local guidance, when available; locate relevant headings first.
  Otherwise use README, maintained artifacts, and the task context; do not require private files or invent missing decisions.
- Read the current state, related accepted decisions, and next tasks before proposing work; preserve settled decisions.
- Distinguish user requirements, accepted decisions, proposals, implementation, and verified results.
- Give each next task a concrete output, dependencies, and a verification criterion. Resolve routine choices autonomously;
  ask only for missing product decisions or information that materially changes scope.
- New game/build/DLC support requires separate evidence; shared archive versions do not prove shared text formats.
- Keep extraction, translation, binary writing, restoration, and in-game appearance as separate verification results.
  Source inspection, unit tests, and dry runs do not establish in-game success.
- Link technical findings to files or exact reference commits. Record commands, artifact paths, and checks actually run;
  label planned or unrun checks. Do not infer unsupported games from incomplete downloads.
- Update superseded text when the user clarifies a requirement. Keep decided and open questions at the plan's end;
  implementation backlog is not an unanswered product decision.
- For a translation project, use `translation/project-workflow.md`; for historical evidence, use `references.md`.

## Milestone housekeeping

- Review task-owned logs and work files after completing a task, preparing a commit, or closing an audit/test milestone.
  This is a workflow checkpoint, not a background schedule or blanket permission to delete files.
- First reconcile accepted decisions, current results, evidence locations and remaining issues into the maintained
  project status and todo. Keep historical results clearly dated; do not treat superseded proposals as current work.
- Inventory cleanup candidates with exact paths, purpose, size and whether they are reproducible or referenced.
  Classify them as disposable, retained evidence, or uncertain. Age, Git-ignore status and a successful exit alone
  do not establish disposability. Follow [test retention](development/testing.md#logs-and-evidence-retention).
- Start with a read-only preview. Delete only verified task-owned disposable targets covered by explicit user
  authorization; otherwise present the candidates for approval. Uncertain ownership or evidence value blocks deletion
  of that target, not unrelated work. Prefer recoverable removal where practical.
- Never recursively delete a workspace root or broad work directory. Preserve user edits, active runs, original inputs,
  first recovery backups, recovery journals/payloads, unresolved failure evidence and `.backups/` document history.
  This policy does not authorize altering installed games, historical references or tracked files.
- After authorized cleanup, report what was removed, approximate space recovered and whether recovery is possible.
  Update evidence links if necessary; never leave a claim of revalidatable evidence pointing to deleted files.
