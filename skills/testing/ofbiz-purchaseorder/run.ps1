# OFBiz P2P agents tests — Windows
$ErrorActionPreference = "Stop"
python -m unittest discover -s "$PSScriptRoot\tests" -t "$PSScriptRoot\tests" -v
exit $LASTEXITCODE
