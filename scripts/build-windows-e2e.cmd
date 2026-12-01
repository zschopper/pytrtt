@echo off
setlocal
cd /d "%~dp0.."
rem Run only on the Windows build machine, after the normal release build.
set "PYTRTT_BUILD_E2E=1"
set "PYTRTT_E2E_BUILD=%LOCALAPPDATA%\PyTRTT\e2e-build-cache"
python -c "import PyInstaller, PySide6, pytest"
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --clean ^
  --workpath "%PYTRTT_E2E_BUILD%\work" ^
  --distpath "%PYTRTT_E2E_BUILD%\dist" ^
  packaging\pytrtt.spec
if errorlevel 1 exit /b 1
echo Test executable: %PYTRTT_E2E_BUILD%\dist\PyTRTT-E2E.exe
echo This test artifact is NOT the release executable. Do not distribute it to end users.
