# Run the OFBiz party agent test skill (PowerShell).
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Push-Location $root
try {
    py -3 -m pytest "skills/testing/ofbiz-party" -v @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
