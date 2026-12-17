# EdgeVision v1.0.0 local recovery

The release copy resides under `%USERPROFILE%\EdgeVision-Backups\v1.0.0` on the measurement laptop. Keep it private. It contains identifiable footage and academic originals. It is on the same drive and cannot protect against drive loss. No cloud upload is involved.

- `EdgeVision.bundle` includes main and phase-2 through phase-6, with the release tip on phase-6. It contains the source, tests, dependency lists, configuration, changelog and guides.
- `private` mirrors the six original documents, both dataset manifests, the 424 reviewed subset members, the single verified checkpoint, traffic example, research outputs, inventories, saved camera evidence and final screenshots. No full MOT archive or virtual environment is included.
- `SHA256SUMS.txt` lists the bundle, restoration guide and each private file. Verify it before copying. Use a new directory, never the live project directory. Keep the entire backup together.

## Restore in PowerShell

The following reads the local copy. Adjust only the backup root if it has moved. The destination must not already exist.

```powershell
$ErrorActionPreference = 'Stop'
$backup = Join-Path $HOME 'EdgeVision-Backups\v1.0.0'
$dest = Join-Path $HOME 'EdgeVision-Restored'
if (Test-Path -LiteralPath $dest) { throw 'Choose a new empty destination name' }
$inventory = Get-Content -LiteralPath (Join-Path $backup 'SHA256SUMS.txt') -Encoding utf8
foreach ($row in $inventory) {
    $hash, $name = $row -split '  ', 2
    if ((Get-FileHash -LiteralPath (Join-Path $backup $name)).Hash -ne $hash) { throw "Mismatch $name" }
}
git clone --branch phase-6 (Join-Path $backup 'EdgeVision.bundle') $dest
if ($LASTEXITCODE) { throw 'Bundle clone failed' }
Get-ChildItem -LiteralPath (Join-Path $backup 'private') -Recurse -File -Force | ForEach-Object {
    $relative = $_.FullName.Substring((Join-Path $backup 'private').Length + 1)
    $target = Join-Path $dest $relative
    New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
    Copy-Item -LiteralPath $_.FullName -Destination $target
}
Set-Location -LiteralPath $dest
git fsck --full
git branch -a
git status --short
git log -1 --oneline
```

Expect a clean working tree. The clone's origin points to the local bundle. No GitHub credentials, system drivers, browser profile, Python environment, unrelated datasets or external permissions are restored. Recreate .venv using [Installation](INSTALLATION_GUIDE.md) in the restored checkout. Verify the existing checkpoint instead of downloading a second copy. Run `.\.venv\Scripts\python.exe scripts\verify_evidence.py`, the tests and launcher before relying on a restored system. For a code-only restore, clone the bundle and omit copying private files. The research audit requires those files.
