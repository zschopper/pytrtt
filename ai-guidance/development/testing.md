# Testing and Verification

- For new behavior, first write a behavior test and confirm it fails for the expected reason; implement minimally,
  then refactor with green tests. Include meaningful error and boundary cases.
- Use temporary directories and protocol fakes for unit tests; avoid internal mocks, network, and installed games.
  Expected bytes/fixtures must be independent of the implementation's formulas.
- Verify shared services with game-independent fixtures as well as targeted game tests.
  Hypothesis supplements deterministic examples. Toolchain smoke tests do not prove translator correctness.
- Game-sample tests require `integration`, `game(ID, build=BUILD)`, and `game_samples`.
  Missing optional samples use `game_samples.require(...)` to skip. Default pytest excludes integration tests.
- Run integration tests only when explicitly requested, on copies:
  `bash scripts/dev.sh run --locked pytest --game tra -m integration`.
  Repeat `--game` for multiple games; `--samples-dir PATH` and `--game-copy tra=PATH` override sample locations.
- Run checks appropriate to the change and report their actual results. Full checks: `bash scripts/check.sh`;
  targeted tests: `bash scripts/dev.sh run --locked pytest tests/TEST_FILE.py -q` (replace the filename).
- Real-Qt GUI tests are opt-in: `bash scripts/test-gui-e2e.sh -q`; default pytest excludes them.
  Follow [GUI E2E](../../docs/gui-e2e.md) for synthetic isolation, runtime requirements and failure artifacts,
  and [Windows acceptance](../../docs/windows-e2e.md) for packaged evidence and separate manual release gates.
- New source directories must be covered by Ruff, mypy, and the check script.
  Documentation changes require Markdown lint; no new behavior tests are needed for prose-only edits.
- For binary changes, verify structural invariants, unchanged bytes, and restoration, not just successful execution.
  Review the final diff for accidental edits; claim in-game success only after an actual game test.

## Logs and evidence retention

- Preserve full diagnostics for failed, interrupted, flaky or unexplained runs until the issue is resolved and their
  retention is explicitly reviewed. A later successful retry does not erase the earlier failure or establish a fix.
- Successful routine development runs may become cleanup candidates after review when their inputs are reproducible,
  no unresolved issue relies on them, and unique results have been recorded. Do not retain every duplicate verbose log
  indefinitely; use bounded/rotating application logs and isolated per-run test output.
- Keep complete release-candidate acceptance evidence until acceptance and retention decisions are settled:
  exact source/build identities and artifact hashes, summary, stage reports, screenshots, required logs and recovery
  payloads/journals. Retain the artifacts needed by the actual verifier; a short summary is not equivalent evidence.
  Do not prune an evidence directory and still claim it can be revalidated.
- Keep first recovery backups and original inputs protected even after successful restoration. Test recovery payloads
  are not ordinary logs. Do not delete the only retained build or diagnostic evidence for an unresolved issue.
- Redact or review paths, console content and other potentially private data before sharing diagnostics.
  Avoid logging translation payloads, secrets or unnecessary environment contents.
- Cleanup must follow [milestone housekeeping](../planning.md#milestone-housekeeping): preview exact targets, respect
  user authorization, preserve uncertain material and report removals. Do not silently add scheduled or automatic deletion.
