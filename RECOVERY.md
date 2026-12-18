# Windows recovery for the final candidate

Keep these two sibling folders together under `%USERPROFILE%\EdgeVision-Backups` on the measurement machine. They contain sensitive academic originals, identifiable media and local records. This is one same-drive recovery set. It cannot protect against failure of that drive.

| Folder | Contents |
| --- | --- |
| v1.0.0 | Immutable accepted Phase 6 backup at be24b3f. Its private directory holds the six academic originals, checkpoint, authorized traffic sample, both dataset manifests, reviewed subsets and research and Phase 6 evidence. |
| final-ui | New complete Git bundle with all seven branches, this guide, private final-ui evidence, the base inventory digest, SHA256SUMS.txt and a post-restore VERIFIED.json receipt. |

The new bundle is independent for code and history. The original backup supplies unchanged private assets. Do not replace its bundle or mix checkout files from the old branch into final-ui. Use only its private tree. The new private layer contains the final browser captures, example exports, guided lesson records and workload. Keep both layers out of Git. Check both inventory fingerprints against the receipts and the approved handoff before recovery.

## Restore into a new directory

In PowerShell run the following with Git available. The destination must be unused. If recovery is interrupted, use a fresh destination for the next attempt.

```powershell
$ErrorActionPreference = 'Stop'
$parent = Join-Path $HOME 'EdgeVision-Backups'
$base = Join-Path $parent 'v1.0.0'
$final = Join-Path $parent 'final-ui'
$dest = Join-Path $HOME 'EdgeVision-Restored'
if (Test-Path -LiteralPath $dest) { throw 'Choose an unused destination' }
$receipt = Get-Content -Raw (Join-Path $final 'VERIFIED.json') | ConvertFrom-Json
if ((Get-FileHash (Join-Path $base 'SHA256SUMS.txt')).Hash -ne $receipt.base_inventory_sha256) { throw 'Wrong base' }
foreach ($layer in @($base,$final)) {
    $index = Join-Path $layer 'SHA256SUMS.txt'
    $check = Get-Content -Raw (Join-Path $layer 'VERIFIED.json') | ConvertFrom-Json
    if ((Get-FileHash $index).Hash -ne $check.inventory_sha256) { throw 'Changed inventory' }
    foreach ($line in (Get-Content -LiteralPath $index -Encoding utf8)) {
        $hash, $name = $line -split '  ', 2
        if ((Get-FileHash -LiteralPath (Join-Path $layer $name)).Hash -ne $hash) { throw "Mismatch $name" }
    }
}
git clone --branch final-ui (Join-Path $final 'EdgeVision.bundle') $dest
if ($LASTEXITCODE) { throw 'Clone failed' }
if ((git -C $dest rev-parse HEAD) -ne $receipt.commit) { throw 'Wrong commit' }
foreach ($layer in @($base,$final)) {
    foreach ($line in (Get-Content (Join-Path $layer 'SHA256SUMS.txt') -Encoding utf8)) {
        $hash, $name = $line -split '  ', 2
        if (!$name.StartsWith('private/')) { continue }
        $target = Join-Path $dest $name.Substring(8)
        if (Test-Path -LiteralPath $target) { throw "Conflict $target" }
        New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
        Copy-Item -LiteralPath (Join-Path $layer $name) -Destination $target
        if ((Get-FileHash -LiteralPath $target).Hash -ne $hash) { throw "Copy error $name" }
    }
}
Set-Location -LiteralPath $dest
git fsck --full
git branch -a
git status --short
git log -1 --oneline
```

Expect a clean worktree. The clone's origin points to the local bundle. Follow [Installation](INSTALLATION_GUIDE.md) to recreate .venv and validate CUDA. Run the test commands in [README](README.md), then `.\.venv\Scripts\python.exe scripts\verify_evidence.py`. Use the local checkpoint and avoid duplicate downloads. No full dataset archive, user browser profile, arbitrary uploads, credentials, Python environment, GPU drivers or external permissions are bundled.
