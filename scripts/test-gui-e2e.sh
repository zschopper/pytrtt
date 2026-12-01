#!/usr/bin/env bash
# Optional local Qt libraries are confined to this test process, never system-wide.
set -euo pipefail
task_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd -- "$task_root"
qt_lib_dir="$task_root/.tools/qt-e2e/root/usr/lib/x86_64-linux-gnu"
if [[ -d "$qt_lib_dir" ]]; then
  if [[ ! -s "$qt_lib_dir/libxkbcommon.so.0" ]]; then
    echo "Local Qt libraries are incomplete. Re-extract the packages in .tools/qt-e2e/debs." >&2
    exit 1
  fi
  export LD_LIBRARY_PATH="$qt_lib_dir${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export PYTHONFAULTHANDLER=1
exec bash scripts/dev.sh run --locked pytest --gui-e2e tests/e2e "$@"
