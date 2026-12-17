$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Missing .venv. Follow INSTALLATION_GUIDE.md first.'
}
& $python (Join-Path $PSScriptRoot 'scripts\launch.py') @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
