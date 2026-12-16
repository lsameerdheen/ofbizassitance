# Run the OFBiz facility & inventory agent test skill (PowerShell).
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Push-Location $root
try {
    py -3 -m pytest "skills/testing/ofbiz-facility_inventory" -v @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
