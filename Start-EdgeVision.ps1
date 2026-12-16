Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONPATH = "src"
& .\.venv\Scripts\python.exe scripts\launch.py
