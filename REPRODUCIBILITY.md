# Reproducing the local study

## Verified offline procedure for the measurement laptop

Run `.\.venv\Scripts\python.exe scripts\verify_evidence.py` from the root. It checks pinned inventories, manifest members and academic originals, copies only necessary local inputs to a temporary workspace, invokes both phases' analysis modules and checks generated files. No model inference or network access is required. **Do not run the individual analysis commands below over the originals.** Their fixed output paths would replace protected evidence.

With the existing interpreter, 12 Phase 4 tables/audit files, seven Phase 5 CSVs and 17 PNGs matched byte for byte. All 17 rebuilt SVGs parsed as XML. SVG dates and generated element IDs may differ. Independent validation of study timing requires the original recordings. Follow [Phase 5 reproduction](PROJECT_EVIDENCE.md) after preparing the Phase 4 subset in a separate checkout. Preserve authoritative manifests and snapshots. Use [Installation](INSTALLATION_GUIDE.md) for versions and weights.

For the bounded release exercise start the launcher, then in another PowerShell terminal run the following. Substitute the API port in use. The test repeats validation frames, leaves raw records in a new JSONL file and stops at 600 seconds or 1,800 attempts, whichever comes first.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe scripts\validate_release.py --port 8000
```

Run from the Windows repository root in PowerShell. See [Installation](INSTALLATION_GUIDE.md) for the four pinned requirements and checkpoint verification. Use the existing .venv. No extra packages were needed. Preserve the recorded runs. Collection directories are named explicitly and isolated from the dashboard. Results remain in ignored runs and data folders. Use a fresh workspace for a new reproduction with the same output names. Keep the six academic originals private.

## Read existing evidence offline

These commands regenerate derived tables and graphs only. They do not run the model. Source files must match the local manifest. Expected files include 112 held block JSONs and per-run snapshot.json. The held snapshot contains the exact frame list, versions, seed, parameters, code revision and order. Warm files include device details and probes. A digest inventory of collected records is in runs/evidence.sha256 on the measurement laptop.

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py -m edgevision.evaluation.metrics
& $py -m edgevision.evaluation.analysis
& $py -m edgevision.evaluation.history_analysis
& $py -m edgevision.evaluation.audit
& $py -m edgevision.evaluation.figures
```

The first command prints both calibration scores. The next creates runs/tables/frames.csv, inventory.csv, mode.csv, profile-mode.csv, seq-mode.csv, seq-profile-mode.csv and paired.csv. The history analysis creates history.csv, polls.csv, maps.csv and stress.csv. The audit writes audit.json. The figures command generates numbered PNG and SVG files 01–15 under runs/figures. Graphic 15 contains adapted CC BY-NC-SA imagery.

## Fresh collection commands in execution order

Close other GPU applications and the optional dashboard for consistency. No manually started server is required. The runner binds a fresh 127.0.0.1 port, verifies the checkpoint, warms the worker, runs three validation-only probes and stops its own server. A working NVIDIA driver, nvidia-smi and loopback access are necessary. The subset fetch is the only data acquisition step and can be skipped when the files exist. Review [terms](DATASET_CARD.md) first. An unavailable or changed range source must fail closed. Do not substitute alternate images into the locked split.

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py scripts\mot_subset.py
Get-FileHash data\splits\mot.json
& $py scripts\check_pacing.py
& $py -m edgevision.evaluation.runner --out pilot --limit 2 --blocks 1
& $py -m edgevision.evaluation.runner --out cal-default --limit 4 --modes P --config configs/default.json
& $py -m edgevision.evaluation.runner --out cal-alternative --limit 4 --modes P --config configs/alternative.json
& $py -m edgevision.evaluation.metrics
Get-Content configs\frozen.json
& $py -m edgevision.evaluation.runner --out held --split held --profile matrix --config configs/frozen.json
& $py -m edgevision.evaluation.reliability
& $py -m edgevision.evaluation.runner --out validation-check --modes B1 --config configs/frozen.json
& $py -m edgevision.evaluation.contention
& $py -m pytest -q
& $py -m pytest -q tests/gpu_yolo.py
& $py -m pip check
```

Apply the offline commands after collection. The validation-check used all 120 validation frames with B1 after freeze solely as an independent coverage check (120 timely, 592 TP, 11 FP, 2,415 FN). Do not replace the historical frozen configuration if a timing-sensitive calibration repeat changes rank. A new study needs independent held data.

## Resume and provenance

Run the identical runner command in the same environment and at the same Git revision to resume incomplete collection. The atomic unit is a chronological method block, up to 15 frames. A partial interrupted block restarts with its context. Existing complete block files are skipped. A changed snapshot refuses reuse. For exploratory runs use a fresh --out name. Additional flags include --manifest data/splits/mot.json, --seed 407, --modes P A2, --split validation, --profile fast, --blocks 1 and --limit 3. These flags do not authorize changing the formal study. Analysis insists on all 1,680 paired attempts. Separate runs for contention and pacing have dedicated output names.

The pilot snapshot names add3a67 as its base. The pilot runner was being tested in the working tree and was committed with the worker PID correction in 4e536bb. Both calibration runs used 4e536bb. The full held collection used c756068. The reliability and full validation check used e616d31. The contention script ran against that same base and is tracked in the subsequent reporting milestone. Recorded data are the authority for elapsed times. Wall scheduling, session IDs, process IDs, multipart boundaries and feedback TTLs can vary.

## What to inspect

- Verify the SHA-256 of the original weights against [Installation](INSTALLATION_GUIDE.md), the manifest hash against [protocol](EXPERIMENT_PROTOCOL.md) and every input against the per-member manifest. The audit recomputes member hashes, original-to-decision identity, timing arithmetic, stationary proxies and failure breakdowns.
- Use the summary CSVs for paired and per-sequence comparisons. Find an exact attempt in runs/held/MOT17-04-FRCNN-1-P.json by source frame, for example 264. Reports preserve JPEG lengths, link events, crop geometry, protocol state, lower scores, detector timing and diagnostic inspection. Never merge historical data into frames.csv.
- Compare both arms of runs/reliability/MOT17-11-FRCNN-0.json and the corresponding -1.json. Polls and versioned revisions are separate. The supplementary unpaced overlap pairs are under runs/contention/probe.json.
