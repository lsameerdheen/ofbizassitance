$ErrorActionPreference = 'Stop'

Push-Location $PSScriptRoot
try {
    py -3 tests/run.py
}
finally {
    Pop-Location
}
