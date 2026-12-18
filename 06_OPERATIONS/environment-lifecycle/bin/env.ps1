#!/usr/bin/env pwsh
# PowerShell wrapper for Windows/macOS/Linux; delegates to the Python lifecycle core.
$ProjectDir = Split-Path -Parent $PSScriptRoot
if ($env:PYTHON) {
    $Python = $env:PYTHON
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $Python = "python3"
} else {
    $Python = "python"
}
& $Python (Join-Path $ProjectDir "lifecycle.py") @args
exit $LASTEXITCODE
