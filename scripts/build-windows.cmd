@echo off
setlocal
set "PYTRTT_BUILD_E2E="
cd /d "%~dp0.."
set "PYTRTT_BUILD_ROOT=%LOCALAPPDATA%\PyTRTT\build-cache"
set "PYTRTT_BUILD_CLEAN="
set "PYTRTT_BUILD_INSTALLER="
for %%A in (%*) do (
  if /I "%%~A"=="--clean" set "PYTRTT_BUILD_CLEAN=--clean"
  if /I "%%~A"=="--installer" set "PYTRTT_BUILD_INSTALLER=1"
)

python -c "import PyInstaller, PIL" >nul 2>nul
if errorlevel 1 (
  echo Installing Windows packaging dependencies...
  python -m pip install "pyinstaller>=6" "pillow>=11"
  if errorlevel 1 exit /b 1
)

python -c "import PySide6; assert (6, 10, 3) <= tuple(map(int, PySide6.__version__.split('.'))) < (6, 11)" >nul 2>nul
if errorlevel 1 (
  echo Installing the supported PySide6 GUI runtime...
  python -m pip install "pyside6>=6.10.3,<6.11"
  if errorlevel 1 exit /b 1
)

python scripts\generate_windows_version.py
if errorlevel 1 exit /b 1
set /p PYTRTT_VERSION=<packaging\version.txt

if not exist "%PYTRTT_BUILD_ROOT%\work" mkdir "%PYTRTT_BUILD_ROOT%\work"
if not exist "%PYTRTT_BUILD_ROOT%\dist" mkdir "%PYTRTT_BUILD_ROOT%\dist"

echo Building PyTRTT %PYTRTT_VERSION% in %PYTRTT_BUILD_ROOT%...
python -m PyInstaller --noconfirm %PYTRTT_BUILD_CLEAN% ^
  --workpath "%PYTRTT_BUILD_ROOT%\work" ^
  --distpath "%PYTRTT_BUILD_ROOT%\dist" ^
  packaging\pytrtt.spec
if errorlevel 1 exit /b 1

if not exist "dist" mkdir "dist"
if exist "dist\PyTRTT.exe" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\archive-windows-exe.ps1 -TargetPath "%CD%\dist\PyTRTT.exe"
  if errorlevel 1 exit /b 1
)
copy /Y "%PYTRTT_BUILD_ROOT%\dist\PyTRTT.exe" "dist\PyTRTT.exe" >nul
if errorlevel 1 exit /b 1
echo Standalone executable: %CD%\dist\PyTRTT.exe

echo Running packaged GUI smoke test...
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$p = Start-Process -FilePath (Join-Path $env:PYTRTT_BUILD_ROOT 'dist\PyTRTT.exe') -ArgumentList '--smoke-test','--debug-log' -NoNewWindow -PassThru; $null = $p.Handle; if (-not $p.WaitForExit(180000)) { if (-not $p.HasExited) { & (Join-Path $env:SystemRoot 'System32\taskkill.exe') /PID $p.Id /T /F }; Write-Error 'Packaged smoke timed out; inspect PyTRTT debug and hang logs.'; exit 1 }; $p.Refresh(); if ($null -eq $p.ExitCode) { Write-Error 'Packaged smoke exit code unavailable.'; exit 1 }; exit $p.ExitCode"
if not "%ERRORLEVEL%"=="0" exit /b 1

if not defined PYTRTT_BUILD_INSTALLER exit /b 0

where ISCC.exe >nul 2>nul
if not errorlevel 1 (
  ISCC.exe /DAppVersion=%PYTRTT_VERSION% packaging\PyTRTT.iss
  if errorlevel 1 exit /b 1
  exit /b 0
)

if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
  "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /DAppVersion=%PYTRTT_VERSION% packaging\PyTRTT.iss
  if errorlevel 1 exit /b 1
  exit /b 0
)

echo PyTRTT.exe was built, but Inno Setup 6 was not found. 1>&2
echo Install Inno Setup or add ISCC.exe to PATH to create the installer. 1>&2
exit /b 2
