$ErrorActionPreference = 'Stop'

# Node is not always on PATH (the dev image ships a bundled node). Resolve a
# usable binary up front so the failure message is actionable.
function Resolve-Node {
    $cmd = Get-Command node -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidates = @(
        (Join-Path $env:ProgramFiles 'nodejs\node.exe'),
        (Join-Path ${env:ProgramFiles(x86)} 'nodejs\node.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\nodejs\node.exe'),
        (Join-Path $env:USERPROFILE '.cache\prisma-python\nodeenv\Scripts\node.exe'),
        (Join-Path $env:USERPROFILE '.lmstudio\.internal\utils\node.exe')
    )
    foreach ($p in $candidates) {
        if ($p -and (Test-Path $p)) { return $p }
    }
    return $null
}

$node = Resolve-Node
if (-not $node) {
    throw 'Node.js >= 22.22 is required for the frontend suite and was not found on PATH.'
}

$npm = Get-Command npm -ErrorAction SilentlyContinue
$app = Join-Path $PSScriptRoot '../../../ofbiz-agent-frontend'
Push-Location $app
try {
    # node_modules may exist with only the app deps; the test stack needs vitest.
    if (-not (Test-Path 'node_modules/vitest')) {
        if (-not $npm) {
            throw "vitest is not installed and npm is unavailable; run 'npm install' in ofbiz-agent-frontend first."
        }
        npm install
    }
    if ($npm) {
        npm test
    }
    else {
        # No npm on PATH: drive vitest with the resolved node binary directly.
        & $node 'node_modules/vitest/vitest.mjs' run
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}
finally {
    Pop-Location
}
