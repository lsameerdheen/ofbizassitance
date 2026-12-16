# Run the OFBiz product agent test skill (PowerShell).
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Push-Location $root
try {
    py -3 -m pytest "skills/testing/ofbiz-product" -v @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
