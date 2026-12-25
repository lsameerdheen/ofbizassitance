param(
    [string[]]$Domains = @(
        'accounting', 'content', 'facility_inventory', 'humanres', 'marketing',
        'orders', 'other', 'party', 'product', 'purchaseorder', 'security',
        'shipment', 'workeffort'
    )
)

$ErrorActionPreference = 'Stop'
$env:RUN_LIVE_API_TESTS = '1'
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repoRoot

$failed = @()
foreach ($domain in $Domains) {
    Write-Host "===== $domain =====" -ForegroundColor Cyan
    & py -3 -m pytest "agents/$domain/tests/test_api_live.py" -q
    if ($LASTEXITCODE -ne 0) { $failed += $domain }
}

if ($failed.Count) {
    Write-Host "Failed domains: $($failed -join ', ')" -ForegroundColor Red
    exit 1
}
Write-Host "All live domain API suites passed." -ForegroundColor Green
