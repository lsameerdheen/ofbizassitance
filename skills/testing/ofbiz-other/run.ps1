# Run the OFBiz other-domain agent test suite from the repository root.
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..\..\..')
try {
    py -3 -m pytest skills/testing/ofbiz-other -v @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
