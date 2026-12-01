# Assemble a portable kit; never execute EXEs or claim acceptance here.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$ReleaseExe,
    [Parameter(Mandatory=$true)][string]$TestExe,
    [Parameter(Mandatory=$true)][string]$OutputRoot
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Native Windows is required.' }
if (Test-Path -LiteralPath $OutputRoot) { throw 'OutputRoot must not exist; previous kits are preserved.' }
$release = (Resolve-Path -LiteralPath $ReleaseExe).Path
$test = (Resolve-Path -LiteralPath $TestExe).Path
$runner = Join-Path $PSScriptRoot 'test-windows-e2e.ps1'
$helper = Join-Path $PSScriptRoot 'run-windows-e2e-kit.ps1'
$guide = Join-Path (Split-Path -Parent $PSScriptRoot) 'docs\windows-e2e.md'
$items = @(
    @{source=$release; name='PyTRTT.exe'; key='release_sha256'},
    @{source=$test; name='PyTRTT-E2E.exe'; key='test_sha256'},
    @{source=$runner; name='test-windows-e2e.ps1'; key='runner_sha256'},
    @{source=$helper; name='run-windows-e2e-kit.ps1'; key='helper_sha256'},
    @{source=$guide; name='windows-e2e.md'; key='guide_sha256'}
)
$hashes = [ordered]@{schema=1}
foreach ($item in $items) {
    $hashes[$item.key] = (Get-FileHash -LiteralPath $item.source -Algorithm SHA256).Hash.ToLowerInvariant()
}
if ($hashes.release_sha256 -eq $hashes.test_sha256) { throw 'Release and test EXEs must be distinct.' }
$root = [IO.Path]::GetFullPath($OutputRoot)
New-Item -ItemType Directory -Path $root | Out-Null
foreach ($item in $items) {
    $destination = Join-Path $root $item.name
    Copy-Item -LiteralPath $item.source -Destination $destination
    if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant() -ne $hashes[$item.key]) {
        throw "Copied file hash mismatch: $($item.name); partial kit retained at $root"
    }
}
$hashes | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root 'build-hashes.json') -Encoding UTF8
Write-Output "Kit prepared: $root"
Write-Output 'No acceptance tests were run. The E2E EXE is not an end-user release.'
