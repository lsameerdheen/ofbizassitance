# Run the OFBiz security agent test suite from the repository root.
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..\..\..')
try {
    py -3 -m pytest skills/testing/ofbiz-security -v @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
