# Evidence index

The six academic originals are private. [Faculty results](FINAL_RESULTS.md), [demonstration steps](FACULTY_DEMO.md), [viva guide](VIVA_TECHNICAL_GUIDE.md) and the [prior-art review](RESEARCH_NOVELTY.md) are separate engineering notes. Local data and generated artifacts below are deliberately absent from Git.

## What can be verified

| Claim | Source and tests | Recorded local evidence |
| --- | --- | --- |
| Phase 4 remained frozen | Git c99c0a2, [original protocol](EXPERIMENT_PROTOCOL.md), [original findings](RESULTS_SUMMARY.md) | [Original inventory](runs/evidence.sha256), [236-file guard](runs/phase5/reference.json) |
| Exact retained pixels | [Store](src/edgevision/camera/retention.py), [schemas](src/edgevision/common/retention.py), [synthetic checks](tests/unit/test_retention.py) | [Guided records](runs/phase5/faculty) |
| Availability and immutable history | [Admission](src/edgevision/server/retention.py), [queue](src/edgevision/server/deferred.py), [camera exchanges](src/edgevision/camera/deferred.py), [HTTP tests](tests/integration/test_retention_http.py) | [Burst records](runs/phase5/independent), [poll cost ledger](runs/phase5/derived/polls.csv) |
| Scheduler investigation | [Original scheduler](src/edgevision/server/scheduler.py), [diagnostics](src/edgevision/followup/scheduler_review.py) | [Validation records](runs/phase5/validation), [crop measurements](runs/phase5/derived/scheduler-crops.csv), [frame measurements](runs/phase5/derived/scheduler-frames.csv) |
| Matched comparison | [Locked design](PHASE5_PROTOCOL.md), [trial collector](src/edgevision/followup/trials.py), [scoring](src/edgevision/followup/report.py) | [Manifest](data/splits/mot13.json), [snapshot](runs/phase5/independent/snapshot.json), [frames](runs/phase5/derived/frames.csv), [blocks](runs/phase5/derived/blocks.csv), [repeats](runs/phase5/derived/repeats.csv), [arms](runs/phase5/derived/arms.csv) |
| Finite workload and priority | [Supplemental replay](src/edgevision/followup/pressure.py), [120-frame synthetic test](tests/integration/test_faculty.py) | [96 GPU frames](runs/phase5/pressure-1797521842088954200.json) |
| Actual console | [Dashboard](src/edgevision/dashboard/app.py), [lessons](src/edgevision/dashboard/scenarios.py), [inspection view](src/edgevision/dashboard/inspection.py) | [Live GPU capture](runs/phase5/screens/Live.png), [last frame](runs/cam-271cfd0ce4b64f2aa3dd73523e75e0f7/4-P/summary.json) |

### Presentation assets

- Historical comparison in [PNG](runs/phase5/derived/historical.png) and [SVG](runs/phase5/derived/historical.svg).
- Matched network comparison in [PNG](runs/phase5/derived/network.png) and [SVG](runs/phase5/derived/network.svg).
- Guided browser captures for [A · preview and crop](runs/phase5/screens/A.png), [B · refusal](runs/phase5/screens/B.png), [C · restoration](runs/phase5/screens/C.png), [D · eviction](runs/phase5/screens/D.png) and [E · expiry](runs/phase5/screens/E.png). Synthetic demonstrations use real HTTP with scripted detections. The live screenshot uses the local YOLO11n model and an unannotated illustration.
- Original [Phase 4 graphs](runs/figures) and [tables](runs/tables) remain separate. The [Phase 5 output inventory](runs/phase5/evidence.sha256) lists the evidence present at handoff.

## Reproduction on Windows

The existing .venv, local weights, original validation subset, and the new manifest are required. Use the project root. These offline commands verify the old inventory and rebuild only the new summaries and plots from local records.

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py -c "from edgevision.followup.trials import check_reference; check_reference()"
& $py -m edgevision.followup.scheduler_review
& $py -m edgevision.followup.report
& $py -m pytest -q
& $py -m pytest -q tests/gpu_yolo.py
& $py -m pip check
```

For a fresh reproduction use a separate local checkout with its own ignored assets. Consult [the Phase 4 setup](REPRODUCIBILITY.md) for the original data and checkpoint. Keep existing copies of recorded results untouched. The independent manifest was acquired by range from the [MOTChallenge train archive](https://motchallenge.net/data/MOT17/) under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Credit Dendorfer et al. and the MOT16 footage credited on the official listing. The [subset fetcher](scripts/mot13.py) verifies ZIP CRC and records SHA-256. MOT17-13-FRCNN is 1920 × 1080 at 25 fps. Files total 6,770,629 bytes including GT and seqinfo. Context 1 precedes frames 2–13 and 376 precedes 377–388. Use the same class and ignore rules as [Phase 4](EVALUATION_METHODS.md).

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py scripts/mot13.py
& $py -m edgevision.followup.trials --validation
& $py -m edgevision.followup.trials
& $py -m edgevision.followup.scheduler_review
& $py -m edgevision.followup.report
& $py -m edgevision.dashboard.scenarios
& $py scripts/launch.py
```

The collector skips completed runs. A partially completed run must use the same snapshot. Every block uses a fresh session. For the optional 96-frame workload, keep the launcher running and run the following in a second PowerShell window at the root with no other replay active.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m edgevision.followup.pressure
```

Reproduce the captured observations from their records. Do not expect identical timings on a fresh run. Screenshots document a particular browser session. The pressure test is validation-only. Its extra status probes are separate diagnostic traffic.
