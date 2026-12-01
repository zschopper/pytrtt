# GUI E2E tests

## Quick start

Set up the locked development environment first with `bash scripts/setup.sh` on x86-64 Linux/WSL.
Setup requires network access; the synthetic tests themselves do not require network access or installed games.
Run the opt-in suite from the repository root:

```bash
bash scripts/test-gui-e2e.sh -q
```

To select a case, pass a pytest expression; to retain output at a chosen location, use a fresh disposable directory:

```bash
bash scripts/test-gui-e2e.sh -q -k 'rollback-failure' --basetemp work/runs/gui-e2e-disposable
```

Do not point `--basetemp` at existing evidence or personal files: pytest may delete that directory.
A successful run exits zero and reports passing tests. A startup error, timeout, crash or failed assertion is a failure,
not an accepted platform limitation; inspect the retained artifacts below before rerunning.
An empty selection or a default pytest run does not verify GUI E2E coverage.

On native Windows, activate the project-local build environment with the locked development dependencies,
then run the equivalent source suite from the repository root in PowerShell or Command Prompt:

```powershell
python -X utf8=0 -m pytest --gui-e2e tests/e2e -q
```

Use the activated environment's Python, not a system interpreter. Native Windows source tests are distinct from
the [packaged EXE workflow](windows-e2e.md), which can run without Python on the acceptance machine.

## Runtime requirements

The wrapper uses the locked project environment. Default pytest runs exclude this suite.
It requires the project's PySide6 dependencies and the operating system libraries needed by QtWebEngine.
On Linux, tests default to the offscreen platform and software rendering, with Chromium's sandbox disabled
only in the isolated test child. This is not an application deployment setting. Use only trusted, local fixtures.
The execution environment must still permit Chromium's process and socket system calls;
`--no-sandbox` does not override a host/container syscall policy. Restricted environments may require
explicitly approved execution outside their command sandbox.

Existing `QT_QPA_PLATFORM` and `QTWEBENGINE_CHROMIUM_FLAGS` values are respected.
Windows does not receive Linux-specific platform settings. The packaged full-cycle preliminary matrix has passed
on native Windows; clean-machine and manual release acceptance remain pending.
On machines without system Qt libraries, the wrapper optionally loads locally extracted Debian libraries from
`.tools/qt-e2e/root/usr/lib/x86_64-linux-gnu`; it never downloads or installs packages or changes shell profiles.
An incomplete local library extraction fails explicitly instead of silently hiding an import error.

## Isolation and artifacts

Each case launches a separate Python process with temporary Steam/Epic discovery roots, catalog, translation package,
archive, preferences and transaction storage. The actual QtWebEngine frontend, WebChannel bridge, discovery adapters,
translation service and archive transactions run together. Mouse and keyboard events drive the rendered interface.
Installed games are never discovered or modified. Cases requiring installed translations seed their preconditions
with the real translation service before opening the GUI.

Artifacts remain below pytest's temporary directory (shown in failure output): `process.log`, `final.png`,
`final.json`, `result.json`, and, for failures after startup, `failure.png` and `failure.json`.
Recovery journals and backups remain inside the fixture. Native crashes include Python fault diagnostics in the log.
Use `--basetemp PATH` only with a disposable directory: pytest owns and may clear that directory.

## Diagnostic logging and retention

With `--debug-log`, the GUI records lifecycle boundaries (window creation, frontend load/readiness,
event-loop exit and WebEngine disposal), process IDs and JavaScript console/renderer diagnostics.
It also records the explicit software-rendering choice and QApplication disposal boundaries.
A per-process `hang-<pid>.log` beside the rotating GUI log dumps Python thread stacks every 60 seconds
until the GUI session returns. This is diagnostic only: a dump does not prove a hang, and cannot explain
native deadlocks on its own. It does not cover interpreter shutdown after the GUI function returns.
The rotating GUI log is bounded to one 5 MB current file plus three backups; watchdog files are not rotated.

Keep full diagnostics for failures, interrupted runs and unresolved anomalies, including the first smoke hang.
For successful development runs, disposable detailed logs may be removed after review if no issue needs them.
For release-candidate runs, preserve the complete evidence directory, exact artifact hashes, summary, stage reports,
screenshots and recovery payloads until release acceptance is settled. The current evidence validator also requires
GUI logs, so deleting them prevents revalidation of that directory. A summary alone is not equivalent evidence.
No automatic cleanup is performed. Logs can contain local paths and console content; review before sharing.

Latest source verification on 2026-12-01: default Linux checks passed 520 tests, with 6 native-Windows-only
skips and 45 deselections. Native Windows with Qt 6.10.3 passed 19 targeted tests and all 26 GUI cases;
the earlier full Linux GUI suite also passed 26 tests. Ruff, formatting, mypy and Markdown passed.
The [Windows record](windows-e2e.md#qt-6103-candidate--2026-12-01) tracks the new artifacts and repeated
default-rendering smoke results separately from the retained Qt 6.10.1 shutdown failures.

## Current coverage and remaining work

The executable cases are in `tests/e2e/test_gui_e2e.py`; their child driver is `tests/e2e/runner.py`.
They implement portions of the documented acceptance scenarios, not complete acceptance of every scenario.

| Scenario | Executable coverage | Still pending |
| --- | --- | --- |
| 01 | Check, install, fresh process, installed state, restore bytes, preserve backups | Clean-machine acceptance |
| 02 | Steam/Epic discovery, navigation, Qt folder picker, custom-folder cycle | Windows shell dialog |
| 03 | Wrong build before/after install, missing/corrupt package, changed source: no writes | Acceptance review |
| 04 | Two transactions, revised/unreadable package, full restoration chain | Acceptance review |
| 05 | Bad backups; archive/backup changed after check; preserve backup payloads | Acceptance review |
| 06 | Exit 86 after real write, fresh process, native recovery, original bytes, new check | Acceptance review |
| 07 | Repeated start, safe exit, failed rollback, stale responses | Acceptance review |
| 08 | HU/EN, clipboard, reset, full keyboard flow, credits | Native Windows screen reader |
| Zoom | Startup regression, Ctrl+wheel and Ctrl+plus do not change zoom | Native Windows input verification |
| 09 | Native preliminary release smoke, test-build scale matrix, evidence checker | Clean-machine/manual acceptance |

The interrupted-write hook wraps the real writer, calls it first, then deliberately terminates the child process.
The safe-exit hook similarly holds an already completed write until the native confirmation is accepted.
Neither hook fabricates a successful backend result. These hooks are test-only and have bounded watchdogs.
The failed-rollback case damages a fixture backup immediately before calling the real restore function;
it verifies an error, a visible window, retained recovery files and no false restoration claim.
The stale-response case holds the older Steam inspection, completes the newer Epic inspection, then releases
the real older worker. Restoring afterwards must affect only Epic. The folder-picker case uses the real Qt
dialog with keyboard/clipboard input and completes install/restore through the custom path, including Unicode.
It deliberately uses Qt's cross-platform dialog, not the Windows shell dialog; shell-dialog acceptance remains open.
The full-cycle case uses two separate child processes; restoring originals must also preserve all backup payloads.
The multiple-instance case installs only the Epic copy, checks that Steam bytes are unchanged, then switches to Steam
and verifies its operation availability does not inherit Epic's installed state. The keyboard case uses only
Tab, Shift+Tab, Enter and Space for language selection, check/install/restore, credits and wizard navigation.

The suite exposed a QtWebEngine startup crash caused by an application-wide Python input event filter.
The production view now filters only its renderer input widget; the zoom case protects startup and zoom behavior.

For native packaged testing, follow [Windows E2E acceptance](windows-e2e.md). The release artifact and the synthetic
test build are deliberately separate; preparing scripts does not mean Windows acceptance has passed.

## Historical verification before the language-directory migration

On 2026-11-30, the expanded Linux offscreen suite passed all 22 cases with explicitly approved execution outside the
restricted command sandbox. Default tests separately passed: 495 passed, 41 deselected, including Windows evidence tests.
Ruff, formatting, mypy and Markdown checks passed. These results do not imply native Windows or packaged-EXE acceptance.

Native Windows preliminary verification on 2026-11-30 passed the release smoke and all eight packaged stages
at Qt factors 100/125/150/200%. Original bytes, three retained backup payloads per fixture and restored journals
were verified. All stage screenshots were reviewed after fixing premature capture during transitions.
Targeted native GUI regressions also verified result-button visibility, keyboard navigation and window disposal
before Qt shutdown. See [Windows E2E](windows-e2e.md) for hashes, evidence mode and remaining acceptance tasks.
The source suite now also contains a separate smoke-disposal regression; the historical 22-case Linux count above
predates that addition.

The subsequent native `python-unavailable-20261130-002` run repeated the complete four-factor matrix with the
external Python installations and launcher unavailable. The build venv could not start, and loaded-module evidence
covered the embedded Python DLLs of all nine application processes. This verifies external-Python independence;
it does not establish offline, clean-machine or manual release acceptance. See the Windows E2E isolation record.

On 2026-12-01 the operator's offline local-kit run `offline-isolated-20261201-033706-c34dc3ad` passed release smoke
and all eight stages with external Python unavailable. Original bytes, backups, journals, screenshots and logs
passed review; Ethernet/Wi-Fi start/end snapshots showed disconnected links. Module observations were not captured
in this run. Actual Windows DPI, the full release-catalog cycle and broader clean-machine acceptance remain pending.

On 2026-12-01 the three added cases (`02-manual`, `07-rollback-failure`, `07-stale`) passed on native Windows
with UTF-8 mode disabled. The rollback regression exposed and fixed an application bug: failed restoration
incorrectly signalled successful safe exit and closed the window. An additional unit regression covers this branch.
These are source-suite results, not a rebuilt release-EXE acceptance run.
Final verification: the complete Linux GUI suite passed 26 tests; default pytest passed 511 tests with 45 deselected.
Native Windows passed all four targeted GUI regressions (the three new cases plus `07-exit`) and four safe-exit
unit tests. Mypy passed 118 source files on both platforms; Ruff, formatting and Markdown checks passed.
The capture driver now records `window_visible` and avoids waiting for animation frames after successful closure;
closed-window grabs are diagnostic artifacts, not visible-screen acceptance evidence.

## Language-directory migration verification

The 2026-12-01 source migration scopes maintained packages and font assets by target language;
the synthetic GUI fixture now uses `translations/fixture-game/hu/translation.json` as well.
The complete Linux GUI suite passed 26 tests after migration, and four targeted native Windows GUI regressions passed.
Full default checks passed: Linux 516 passed, 3 native-Windows-only skips, 45 deselected;
Windows 517 passed, 2 documented platform skips, 45 deselected, with UTF-8 mode disabled.
Mypy passed 120 source files on both platforms. Markdown, Ruff, formatting and `git diff --check` passed.
Kit preparation and confirmation/hash gates have three additional native PowerShell tests using fake EXE bytes;
they do not execute applications or establish packaged acceptance.

The first recorded EXE hashes predate this layout migration. Subsequently, both EXEs were rebuilt from clean
commit `6c29f01`; the isolated preliminary release smoke and all eight packaged stages passed.
See the [post-migration build record](windows-e2e.md#post-migration-build-and-preliminary-verification)
for exact hashes, evidence and the unresolved initial direct-smoke hang. Offline/Pythonless isolation was not
claimed for the new binaries; clean-machine and manual release acceptance remain pending.
