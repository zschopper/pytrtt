# Windows packaged E2E acceptance

## Current status and reading order

The scripts and synthetic source tests are implemented. The latest source verification after the 2026-12-01
language-directory migration passed on Linux and native Windows; see [source-suite results](gui-e2e.md).
Both EXEs were rebuilt from clean commit `6c29f01` after that migration. The isolated preliminary matrix passed;
see the latest build record below. A repeated version string does not identify a build.

Start with **Build machine preparation**, then run the transferred kit as documented under
**Automated run on the acceptance VM**. Use preliminary mode on a development machine; do not confirm isolation
that was not actually established. Review the evidence and complete the manual checklist before release approval.
Clean-machine acceptance, actual Windows display-setting scaling, shell-dialog/accessibility checks and a full
release-catalog cycle on an explicitly approved disposable game copy remain pending.

## Post-migration build and preliminary verification

On 2026-12-01, both version `0.2.0` artifacts were rebuilt from clean source commit `6c29f01`:

- Release SHA-256: `FCE95C85FE873BAEAC706BE34A2D2632912BA295E2E056D09FCC9209F899C45C`.
- Test SHA-256: `55BC6F6E238C60FF6982C17FA4850344B88245E201982AEE379DCE009BBB26C3`.
- Build record: `release-refresh-20261201-052200-3e6e288a` under the local build-records directory.
- Evidence: `layout-20261201-053113-e94043ea` under the local E2E-results directory.
- Transfer kit: `transfer-kit-layout-20261201-053113-e94043ea` under the local PyTRTT user-data directory.

The tracked kit preparation/run helpers passed with these actual EXEs. The isolated release smoke exited zero;
all eight install/restore stages at Qt factors 100/125/150/200% exited zero. The preliminary evidence validator
verified distinct processes, restored original bytes, unchanged backups and restored journals. All eight stage
screenshots were inspected: the primary footer controls were visible without overlap; long result pages scroll.
Both PyInstaller Analysis inventories contained exactly the 21 catalog-allowlisted translation/font files,
using the new language directories. No installed games were modified.

The initial direct smoke launched by the build script hung without a window and its exact child process was
manually stopped. That first attempt is not a pass, even though its parent allowed the build script to continue.
The subsequent isolated bounded smoke passed. The first hang's cause remains undetermined; retain it as a
reliability caveat rather than treating the successful matrix as proof it was fixed.
This new run does not establish offline, Pythonless, clean-machine or manual release acceptance.

## Historical packaged verification

Native Windows preliminary verification passed on 2026-11-30: release GUI smoke and the test-only
install/restart/recognize/restore workflow at Qt factors 100/125/150/200%. All eight stages exited zero;
the evidence checker verified original bytes, unchanged recovery payloads and restored journals.
All eight screenshots and the application logs were reviewed. Clean-machine release acceptance remains pending.

The retained run is `preliminary-20261130-004`. Build environment: Windows 10 build 19045, PowerShell 5.1,
Python 3.14.7, PyInstaller 6.22.3 and Qt/PySide6 6.10.1. Artifact SHA-256 values:

- Release: `F6DE63E9430DDA0EA1A4ABA13C67D8CDEBF88A5DF704190FABAF39965A1B28C1`.
- Test: `78FA0708EB190FEBF856578034F3CF0AA1DDFA431C19AF011B563E147D50E57E`.

Earlier retained attempts exposed stripped test assertions, result buttons below the viewport, a WebEngine
shutdown hang and screenshots captured during page transitions. Test builds now preserve assertions; result actions
stay in the footer; the GUI destroys its window before Qt teardown; captures wait for animations and rendering.
The verifier has 18 passing targeted tests, including explicit preliminary-mode and separate-process checks.
The earlier run did not isolate external Python. The additional isolation run below verifies that dependency
independence. The offline workflow also passed on 2026-12-01 as recorded below; actual Windows DPI behavior
and a release-catalog cycle remain unverified.

## Two artifacts, two different claims

The Windows runner retains per-process stdout/stderr under `processes/` and an `events.jsonl` with start,
exit/timeout, PID and elapsed-time records. GUI debug logs include lifecycle markers; a debug-only Python stack
watchdog records long-running sessions. The build-script smoke also enables debug logging and has a 180-second
external timeout. These source changes require rebuilding both EXEs before their in-process diagnostics are available;
the recorded `6c29f01` binaries above do not contain the new instrumentation.
See [diagnostic retention](gui-e2e.md#diagnostic-logging-and-retention) before deleting logs or sharing evidence.

The normal `PyTRTT.exe` embeds the release catalog and translation packages. It has no fixture injection switch.
Its automatic check here is `--smoke-test --debug-log`: load the packaged GUI and actual WebChannel, then exit.

`PyTRTT-E2E.exe` is a separate, test-only one-file build of the same spec, Qt resources and translation data.
It embeds the existing real-Qt E2E driver and synthetic fixture instead of the release entry point.
It redirects only catalog/discovery/storage inputs; the real bridge, translation service, archive readers/writers
and recovery code run unchanged. Never distribute this test executable as a release.

Its install and restore stages run in separate processes at Qt scale factors 1, 1.25, 1.5 and 2.
This verifies the packaged synthetic workflow, not a full workflow through the unmodified release catalog.
Qt scale overrides are also not proof of actual Windows display-setting behavior.
The release build's full workflow and actual OS scaling remain explicit manual acceptance tasks.

## Build machine preparation

Use a native Windows build machine with the supported, project-local Python environment and locked development
and packaging dependencies. Keep Python on the build machine, not on the acceptance VM.
The test build additionally requires pytest because the reusable fixture driver uses pytest's path-input patch helper.
Do not install dependencies into system Python. Use the same source tree for both builds and retain the commit ID,
working-tree status and build output so the evidence can be tied to the exact code used.

From the repository root in an activated native build environment:

```bat
scripts\build-windows.cmd
scripts\build-windows-e2e.cmd
```

Stop if either command fails. The normal build clears the test-build flag; the test build sets it only in its own
process. Output files:

- Release: `dist\PyTRTT.exe`.
- Test: `%LOCALAPPDATA%\PyTRTT\e2e-build-cache\dist\PyTRTT-E2E.exe`.

In PowerShell, record the two independent identities:

```powershell
Get-FileHash .\dist\PyTRTT.exe -Algorithm SHA256
Get-FileHash "$env:LOCALAPPDATA\PyTRTT\e2e-build-cache\dist\PyTRTT-E2E.exe" -Algorithm SHA256
```

Copy both EXEs and `scripts\test-windows-e2e.ps1` to an empty folder on the test VM.
No repository checkout, Python installation or installed games are needed there.

Alternatively, create a transferable kit with tracked scripts instead of machine-local helpers:

```powershell
.\scripts\prepare-windows-e2e-kit.ps1 `
  -ReleaseExe .\dist\PyTRTT.exe `
  -TestExe "$env:LOCALAPPDATA\PyTRTT\e2e-build-cache\dist\PyTRTT-E2E.exe" `
  -OutputRoot "$env:LOCALAPPDATA\PyTRTT\transfer-kit-001"
```

The destination must not exist. This only copies the two distinct artifacts, runner, helper and guide, verifies
copied hashes and writes `build-hashes.json`; it does not run EXEs or establish acceptance.
Copy that entire folder to the test machine. From the copied folder, use `run-windows-e2e-kit.ps1` with a new
`-OutputRoot` and the same confirmation switches documented below, or `-Preliminary` on a development machine.
The helper verifies the runner hash before invoking it; the runner verifies both EXE hashes before execution.
If local script policy blocks execution, a process-only invocation is sufficient:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run-windows-e2e-kit.ps1 `
  -OutputRoot 'C:\PyTRTT Acceptance\run-001' -OfflineConfirmed -PythonlessConfirmed
```

Only confirm isolation after actually checking it. Hash manifests detect changed files; they are not digital signatures.

## Automated run on the acceptance VM

Use an interactive Windows 10/11 desktop, not a service/session without a desktop.
Record Windows version, display resolution, actual OS scaling and whether this is a VM or physical machine.
Disconnect the VM network and confirm no Python installation is available. The switches below record the operator's
confirmation; they do not prove network isolation or uninstall/check Python. The runner never changes network settings.

Run the following from the copied test folder, substituting the recorded hashes:

```powershell
.\test-windows-e2e.ps1 `
  -ReleaseExe .\PyTRTT.exe `
  -TestExe .\PyTRTT-E2E.exe `
  -ReleaseSha256 '<64-character release SHA-256>' `
  -TestSha256 '<64-character test SHA-256>' `
  -OutputRoot 'C:\PyTRTT Acceptance\run-001' `
  -OfflineConfirmed -PythonlessConfirmed
```

Use a new, nonexistent `OutputRoot` for every run. Do not select a repository or game installation.
For a preliminary check on a development machine, use `-Preliminary` instead of `-PythonlessConfirmed`.
`-OfflineConfirmed` is optional in preliminary mode; supply it only when actually offline.
This mode records the real confirmations without claiming a clean Pythonless machine. The strict acceptance evidence
checker deliberately rejects it as Pythonless acceptance. Use its explicit `--preliminary` mode to validate
the complete workflow evidence without claiming clean-machine acceptance.
Temporarily renaming an external Python installation does not make the machine a clean acceptance VM.
The runner copies the EXEs into a space/accent-containing subdirectory and launches from there.
It preserves previous outputs, journals and first recovery backups. It restores process environment variables
after running. Do not set `QT_QPA_PLATFORM=offscreen` or disable Chromium's sandbox on the acceptance VM.

The four runs install only newly generated synthetic archives, restart, recognize the installed state, restore
the original bytes, check reinstallation availability and retain recovery payloads. Stage evidence includes Qt version,
requested scale, observed device pixel ratio, process identity, EXE hash and screenshots.
Visible primary buttons are checked for viewport escape and mutual overlap at the final page of each stage.
This geometric check is limited: it does not replace checking every page, physical screen clipping or keyboard use.

If the run fails, keep the entire output directory. Do not remove recovery data or retry in the same folder.
A timeout stops only the exact child process started by this runner; it is a failed run, not successful acceptance.

## Manual acceptance still required

Record each result with the release EXE's SHA-256 and actual Windows display settings:

- Launch the unmodified release EXE offline, outside the repository, from the copied accent-containing directory.
- At actual Windows scaling 100/125/150/200%, restart the application and inspect every wizard page and native dialog.
  Check clipping, overlapping controls, text readability, keyboard access and focus order. Save screenshots.
- A full install/restart/restore cycle through the release catalog requires a separately approved disposable game copy
  matching a release package. This runner does not authorize or modify installed games. Without such a copy, mark
  this part **not run**, not passed. The synthetic test-build cycle cannot close it.
- Keep screen-reader results separate. Do not claim accessibility based only on screenshots or DOM geometry.

Do not mark E2E-09 complete until these manual results and the automated evidence are reviewed.

## Return and review the output

Return the whole `OutputRoot` folder, or an archive preserving its relative paths. It contains:

- `summary.json`: hashes, smoke result, four-scale matrix, exit codes and explicit pending manual acceptance.
- `Application space …`: the exact two EXEs used (large; retain them for hash verification).
- `release-user\PyTRTT\logs`: release smoke diagnostics.
- `runs\100`, `125`, `150`, `200`: stage JSON reports, screenshots, debug logs, synthetic archives and journals/backups.

Also provide the manual checklist, build revision/status and actual OS display settings.
If transfer size is a problem, agree on a reduced report separately; the checker below expects the complete folder.
Artifacts may include local paths and machine details. Review them before sharing outside the project.

Back in the development checkout, inspect returned data without executing its EXEs:

```bash
bash scripts/dev.sh run --locked python scripts/windows_e2e_evidence.py '/path/to/returned/run-001'
```

The checker verifies EXE hashes, all eight stages, separate process IDs, settled screenshots, layout flags,
restored archive bytes,
retained backup hashes and restored journal states. Missing, inconsistent or failed evidence produces a nonzero exit.
Even complete automated evidence returns `release_acceptance: pending-manual-review`.
This is a consistency check, not signed proof of execution or a substitute for reviewing screenshots and logs.

For evidence recorded with `-Preliminary`, use the same checker with an explicit mode:

```powershell
python scripts/windows_e2e_evidence.py 'C:\PyTRTT Acceptance\preliminary-run' --preliminary
```

This performs the same matrix, byte, backup and journal checks. Its result explicitly reports
`mode: preliminary`, `pythonless_acceptance: not-verified` and `offline_acceptance: not-verified`.
Without this option, preliminary evidence is rejected, even if acceptance confirmations were incorrectly added.

## External Python independence verified

The requirement is operation without an external Python installation. Making known external installations
unavailable can verify this behavior; a clean-machine test separately checks the wider deployment environment.

On 2026-11-30, `python-unavailable-20261130-002` passed release smoke and all eight packaged stages while the
operator-authorized Python 3.11, Python 3.14 and launcher directories were temporarily renamed.
The existing build venv failed to start (exit 103: missing base Python), and the original installation paths
were absent throughout the observed application stages. The EXEs used the same hashes recorded above.
All nine application processes loaded `python314.dll` and `python3.dll` from their own `_MEI…` extraction directory;
18 module observations covered every stage process and the release smoke process.
Original archive bytes, retained recovery payloads and restored journals passed validation; all eight screenshots
and application logs were reviewed. All three Python directories were restored, with no overwrite or collision.

The supplemental `isolation.json` and `review.json` record this external-Python independence claim.
The runner remained in `-Preliminary` mode because offline/clean-machine acceptance was not established.
The generic checker consequently retains its conservative `pythonless_acceptance: not-verified` result;
the separate isolation evidence establishes the narrower runtime-independence requirement without changing
acceptance confirmations or weakening any checks. Actual Windows DPI and manual release acceptance remain pending.

## Offline isolated workflow verified

On 2026-12-01 the operator ran the self-contained local kit while disconnected from the network and with the
three external Python/launcher directories renamed. The retained run is
`offline-isolated-20261201-033706-c34dc3ad` (03:37-03:40 Europe/Budapest), using the unchanged EXE hashes above.
Release smoke, all eight stages and the local controller exited zero. Original bytes, three unchanged recovery
payloads per fixture, restored journals and reinstallation availability passed review. All eight screenshots and
the application logs were reviewed. Both Ethernet and Wi-Fi were `Disconnected` in the start/end adapter snapshots;
virtual WSL/Hyper-V/TAP adapters remained up. These snapshots support the operator's offline confirmation;
they are not a continuous network-traffic trace.

The external venv failed with exit 103 because its base Python was unavailable. All original installation paths
were absent at the isolation check and all three directories were restored without collision afterwards.
This run's module-observation list is empty, so it provides no new DLL-origin inventory; the earlier isolation
run's 18 module observations remain separate evidence with the same EXE identities.

The standard checker passes with `--preliminary`. Its conservative `offline_acceptance: not-verified` result
is unchanged: the additional `review.json`, original controller record and adapter snapshots document the verified
offline workflow without converting this development machine into clean-machine or manual release acceptance.
The original `summary.json` remains `preliminary: true`, `offline_confirmed: true`, `pythonless_confirmed: false`.

## Native base-test portability verification

On 2026-12-01 the separate Windows base-test failures were fixed: rooted Windows GUI resource names are rejected,
the profile fixture uses explicit UTF-8, and mode-preservation tests compare actual filesystem-supported modes
including the journal metadata. TIGER source-change checks run independently of symlink creation privileges.
Only the separate symlink case skips on Windows error 1314; other errors still fail.

Locking uses typed platform-specific imports selected with `sys.platform`, retaining Windows byte-range locks
and POSIX `flock` without suppressing type errors. The five Windows `fcntl` errors are resolved.
Linux verification: 510 passed, 42 deselected. Native Windows with `-X utf8=0`: 508 passed, 2 skipped,
42 deselected. The other Windows skip covers POSIX case-sensitive directory identity.
Full mypy passed on both platforms for 118 source files; Ruff and formatting also passed.

From an activated Windows development environment in the repository root:

```powershell
python -X utf8=0 -m pytest -q
python -m mypy --cache-dir "$env:LOCALAPPDATA\PyTRTT\typecheck-cache\portability-20261201"
```

Use a local Windows cache: SQLite caching on the WSL share produced `database is locked`.
These are source-level checks, not a rebuilt release or additional packaged E2E/game acceptance.

## Refreshed packaged artifacts, 2026-12-01

Both native 0.2.0 artifacts were rebuilt after the failed-safe-exit fix. Version strings alone do not identify builds:

- Release SHA-256: `4DC15D44AE89CBCA1FEF44D1457D351BD4D0731ED01DD2715743FA766B447B1C`.
- Test SHA-256: `EFBFDE2EEC0981F3E7D395D68E42502486118CE272867888E693C3499E9BAC58`.

Run `refresh-20261201-042646-4a5f54e1` passed release smoke and all eight packaged stages at the four Qt factors.
The preliminary evidence checker verified original bytes, unchanged backups, restored journals and layout checks;
all eight screenshots were reviewed. This new run does not claim offline or external-Python isolation.
Earlier offline/isolation evidence remains specific to the earlier artifact hashes.

The build record is `%LOCALAPPDATA%/PyTRTT/e2e-build-records/release-refresh-20261201-041325-77dc4771`.
It retains artifact hashes, summary transcript, PyInstaller analysis/warnings and the previous test executable.
The previous release is retained as `dist/PyTRTT-v0.2.0.6.exe`. The working-tree source snapshot is local;
no clean commit or published release is claimed.

An earlier attempt, `refresh-20261201-042148-4f4fb7f9`, lost its controller before final summary completion.
Its evidence remains unchanged and is correctly rejected as incomplete; it was not manually marked successful.
The repeated run used durable Windows stdout/stderr logs and completed normally.

The transferable test kit is `%LOCALAPPDATA%/PyTRTT/clean-windows-kit-20261201-042646-4a5f54e1`.
It contains both EXEs, pinned hashes, the runner and a confirmation-gated helper. It is not an end-user distribution.
No clean Windows VM is currently available; clean-machine acceptance is deferred, not passed or replaced by Python renaming.
Actual Windows display scaling and the approved release-catalog game-copy cycle remain pending.

## Language-layout source verification

After the 2026-12-01 language-directory migration, the full native Windows default suite passed
517 tests with 2 documented skips and 45 deselections (`-X utf8=0`). Four targeted GUI regressions and
three native kit tests passed; the latter use fake EXE bytes and never execute them.
The Windows version generator now explicitly writes LF endings on every platform, protected by a native regression.
Full mypy passed 120 source files on Windows and Linux. The full Linux GUI suite passed 26 tests;
Linux default checks passed 516 tests with 3 native-Windows-only skips and 45 deselections.

That source-only checkpoint did not rebuild the EXEs. The subsequent
[post-migration build](#post-migration-build-and-preliminary-verification) provides fresh hashes and preliminary
packaged evidence for the new layout; it does not extend the earlier offline/isolation claims to those binaries.
