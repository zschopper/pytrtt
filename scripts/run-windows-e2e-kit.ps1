# Run a prepared kit without Python or a repository checkout.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$OutputRoot,
    [switch]$OfflineConfirmed,
    [switch]$PythonlessConfirmed,
    [switch]$Preliminary,
    [switch]$SoftwareRendering
)
$ErrorActionPreference = 'Stop'
if ($Preliminary -and $PythonlessConfirmed) { throw 'A preliminary run must not claim Pythonless acceptance.' }
if (-not $Preliminary -and (-not $OfflineConfirmed -or -not $PythonlessConfirmed)) {
    throw 'Confirm an offline Windows machine without installed Python, or explicitly select -Preliminary.'
}
$hashes = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'build-hashes.json') -Raw | ConvertFrom-Json
if ($hashes.schema -ne 1) { throw 'Unsupported kit manifest schema.' }
$runner = Join-Path $PSScriptRoot 'test-windows-e2e.ps1'
if ((Get-FileHash -LiteralPath $runner -Algorithm SHA256).Hash.ToLowerInvariant() -ne $hashes.runner_sha256) {
    throw 'Test runner hash mismatch.'
}
$arguments = @{
    ReleaseExe = Join-Path $PSScriptRoot 'PyTRTT.exe'
    TestExe = Join-Path $PSScriptRoot 'PyTRTT-E2E.exe'
    ReleaseSha256 = $hashes.release_sha256
    TestSha256 = $hashes.test_sha256
    OutputRoot = $OutputRoot
    OfflineConfirmed = $OfflineConfirmed
    PythonlessConfirmed = $PythonlessConfirmed
    Preliminary = $Preliminary
    SoftwareRendering = $SoftwareRendering
}
& $runner @arguments
