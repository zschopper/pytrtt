# Run in an interactive, offline Windows test VM; no Python or repository is required.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$ReleaseExe,
    [Parameter(Mandatory=$true)][string]$TestExe,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$ReleaseSha256,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$TestSha256,
    [Parameter(Mandatory=$true)][string]$OutputRoot,
    [switch]$OfflineConfirmed,
    [switch]$PythonlessConfirmed,
    [switch]$Preliminary,
    [switch]$SoftwareRendering
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Native Windows is required.' }
if ($Preliminary -and $PythonlessConfirmed) {
    throw 'A preliminary run must not claim Pythonless acceptance.'
}
if (-not $Preliminary -and (-not $OfflineConfirmed -or -not $PythonlessConfirmed)) {
    throw 'Confirm the VM is offline and has no installed Python before running.'
}
if (Test-Path -LiteralPath $OutputRoot) { throw 'OutputRoot must not exist; previous evidence is preserved.' }
$releaseSource = (Resolve-Path -LiteralPath $ReleaseExe).Path
$testSource = (Resolve-Path -LiteralPath $TestExe).Path
if ((Get-FileHash -LiteralPath $releaseSource -Algorithm SHA256).Hash -ne $ReleaseSha256) {
    throw 'Release EXE SHA-256 mismatch.'
}
if ((Get-FileHash -LiteralPath $testSource -Algorithm SHA256).Hash -ne $TestSha256) {
    throw 'Test EXE SHA-256 mismatch.'
}
$root = [IO.Path]::GetFullPath($OutputRoot)
# ASCII source also works under Windows PowerShell 5.1 without a UTF-8 BOM.
$accentName = -join (@(0xE1,0x72,0x76,0xED,0x7A,0x74,0x171,0x72,0x151) | ForEach-Object { [char]$_ })
$app = Join-Path $root ("Application space " + $accentName)
New-Item -ItemType Directory -Path $app -Force | Out-Null
Copy-Item -LiteralPath $releaseSource -Destination (Join-Path $app 'PyTRTT.exe')
Copy-Item -LiteralPath $testSource -Destination (Join-Path $app 'PyTRTT-E2E.exe')
$summary = [ordered]@{
    schema = 1; platform = 'win32'; windows_version = [Environment]::OSVersion.VersionString
    offline_confirmed = [bool]$OfflineConfirmed; pythonless_confirmed = [bool]$PythonlessConfirmed
    preliminary = [bool]$Preliminary
    software_rendering = [bool]$SoftwareRendering
    release = @{sha256=$ReleaseSha256.ToLowerInvariant(); smoke_exit_code=$null}
    test = @{sha256=$TestSha256.ToLowerInvariant()}
    runs = @(); status = 'running'; manual_release_acceptance = 'pending'
}
function Save-Summary {
    $summary | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $root 'summary.json') -Encoding UTF8
}
function Invoke-TestProcess([string]$Exe, [string[]]$Arguments, [string]$Label,
    [ValidateRange(1,180000)][int]$TimeoutMilliseconds = 180000) {
    $logs = Join-Path $root 'processes'
    New-Item -ItemType Directory -Path $logs -Force | Out-Null
    $name = $Label -replace '[^a-zA-Z0-9-]', '_'
    $clock = [Diagnostics.Stopwatch]::StartNew()
    $process = Start-Process -FilePath $Exe -ArgumentList $Arguments -WorkingDirectory $app -PassThru `
        -RedirectStandardOutput (Join-Path $logs ($name + '.stdout.log')) `
        -RedirectStandardError (Join-Path $logs ($name + '.stderr.log'))
    # Cache the handle before exit; PowerShell 5.1 can otherwise lose redirected child exit codes.
    $null = $process.Handle
    @{event='started'; label=$Label; pid=$process.Id; utc=[DateTime]::UtcNow.ToString('o')} |
        ConvertTo-Json -Compress | Add-Content -LiteralPath (Join-Path $logs 'events.jsonl') -Encoding UTF8
    if (-not $process.WaitForExit($TimeoutMilliseconds)) {
        @{event='timeout'; label=$Label; pid=$process.Id; elapsed_ms=$clock.ElapsedMilliseconds} |
            ConvertTo-Json -Compress | Add-Content -LiteralPath (Join-Path $logs 'events.jsonl') -Encoding UTF8
        # The retained handle anchors this exact root; never target applications by name.
        # Onefile builds have a parent bootloader and a Python child, so stop the whole tree.
        if (-not $process.HasExited) {
            & "$env:SystemRoot\System32\taskkill.exe" /PID $process.Id /T /F 2>&1 |
                Out-File -LiteralPath (Join-Path $logs ($name + '.termination.log')) -Encoding UTF8
            $terminationCode = $LASTEXITCODE
            @{event='tree-termination'; label=$Label; pid=$process.Id; code=$terminationCode} |
                ConvertTo-Json -Compress | Add-Content -LiteralPath (Join-Path $logs 'events.jsonl') -Encoding UTF8
        }
        throw "Timeout: $Label (PID $($process.Id)); evidence retained at $root"
    }
    $process.Refresh()
    @{event='exited'; label=$Label; pid=$process.Id; code=$process.ExitCode; elapsed_ms=$clock.ElapsedMilliseconds} |
        ConvertTo-Json -Compress | Add-Content -LiteralPath (Join-Path $logs 'events.jsonl') -Encoding UTF8
    if ($process.ExitCode -ne 0) { throw "$Label exited with code $($process.ExitCode)" }
    return $process.ExitCode
}
$savedEnvironment = @{}
foreach ($key in @('LOCALAPPDATA','QT_SCALE_FACTOR','QT_QPA_PLATFORM','QTWEBENGINE_CHROMIUM_FLAGS')) {
    $savedEnvironment[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
}
try {
    # Native platform and sandbox defaults: never inherit Linux/headless test settings.
    Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
    Remove-Item Env:QTWEBENGINE_CHROMIUM_FLAGS -ErrorAction SilentlyContinue
    Remove-Item Env:QT_SCALE_FACTOR -ErrorAction SilentlyContinue
    if ($SoftwareRendering) { $env:QTWEBENGINE_CHROMIUM_FLAGS = '--disable-gpu' }
    $env:LOCALAPPDATA = Join-Path $root 'release-user'
    $summary.release.smoke_exit_code = Invoke-TestProcess (Join-Path $app 'PyTRTT.exe') @('--smoke-test','--debug-log') 'release smoke'
    Save-Summary
    foreach ($scale in @(100,125,150,200)) {
        $relative = "runs/$scale"
        $fixture = Join-Path $root $relative
        $env:QT_SCALE_FACTOR = ($scale / 100.0).ToString([Globalization.CultureInfo]::InvariantCulture)
        $run = [ordered]@{scale=$scale; directory=$relative; status='running'; stage_exit_codes=@()}
        $summary.runs += $run
        Save-Summary
        foreach ($stage in @('01-install','01-restore')) {
            $code = Invoke-TestProcess (Join-Path $app 'PyTRTT-E2E.exe') @($stage, ('"{0}"' -f $fixture)) "$scale/$stage"
            $run.stage_exit_codes += $code
            Save-Summary
        }
        $run.status = 'passed'
        Save-Summary
    }
    $summary.status = 'automated-passed-manual-pending'
} catch {
    $summary.status = 'failed'
    $summary['error'] = $_.Exception.ToString()
    throw
} finally {
    Save-Summary
    foreach ($key in $savedEnvironment.Keys) {
        [Environment]::SetEnvironmentVariable($key, $savedEnvironment[$key], 'Process')
    }
    Write-Host "Evidence retained: $root"
}
