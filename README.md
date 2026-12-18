# EdgeVision v1.0.0

**Feedback-Driven Selective Region Retention and Deferred Recovery for Bandwidth-Constrained Edge Object Detection**

Proposed title pending supervisor approval. The academic originals retain the earlier title. This private B.Tech research prototype runs a camera and a FastAPI detection worker on one Windows laptop. The camera sends a compressed preview. The server can request exact crops. When live time or bytes run out, selected pixels can survive full-frame eviction for a separate historical revision. A detection can be wrong and an unassessed area can contain missed objects.

## Start here

For a new checkout follow [Installation and asset checks](INSTALLATION_GUIDE.md). In PowerShell from the prepared project root run one launcher.

```powershell
.\Start-EdgeVision.ps1
# Alternative if PowerShell scripts are restricted
.\.venv\Scripts\python.exe scripts\launch.py
```

Wait for [Streamlit](http://127.0.0.1:8501). Press **Home → Start Faculty Demo** for the guided presentation. Open **How the Backend Works** for the implementation walkthrough. [Browse the latest local screenshots](runs/faculty-ui/screens).

For individual demonstrations use **Image Analysis → Use sample image → Fast Network → Analyze Image** for actual CUDA inference, then **Compare Transmission Methods**. Inspect the completed HTTP exchange in **Network Communication**. Use **Video Analysis** for sequential samples and history. **Project Demonstration → D → Run Demonstration** shows a scripted example of retention after eviction. **Research Results** opens the checksum-verified studies.

This presentation branch is based on the preserved `final-ui` checkpoint at `5a2cfbc`. The existing backup covers that checkpoint. See the [six-minute script](FACULTY_PRESENTATION_SCRIPT.md) and [team plan](TEAM_PRESENTATION_PLAN.md). Stop both services with Ctrl+C in the launching terminal. Use [the manual](USER_MANUAL.md), [faculty workflow](FACULTY_DEMO.md) and [troubleshooting](TROUBLESHOOTING.md).

## Verify

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q tests/gpu_yolo.py
.\.venv\Scripts\python.exe -m pip check
```

For a same-pixel comparison with the default running API, in another terminal use the following command. This demonstration CLI records acknowledgements and diagnostic snapshots. For delivery measurements use the dashboard or study collector.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m edgevision.camera.camera --input data/raw/traffic.mp4 --variant all --limit 3 --stride 15 --up 2 --down 5 --rtt 20 --deadline 1000
```

Use **Video Analysis → Open saved replay lab**. Refresh saved evidence and select a new record under **Baselines**. Timing and requests can vary. To check the existing private study without overwriting results use `.\.venv\Scripts\python.exe scripts\verify_evidence.py` on the measurement laptop.

## Study and release

FIFO produced 100 live gains versus adaptive P's 43 in the original comparison. In the separate follow-up, region storage yielded 19 historical gains per repeat versus 12 with managed frames on one extra video, with higher traffic and more false positives. See [results](FINAL_RESULTS.md), [limitations](LIMITATIONS.md), [evidence](PROJECT_EVIDENCE.md), [methods](EVALUATION_METHODS.md), [reproduction](REPRODUCIBILITY.md), [prior art](RESEARCH_NOVELTY.md) and [viva questions](VIVA_TECHNICAL_GUIDE.md).

- [Release notes](CHANGELOG.md), [acceptance](RELEASE_CHECKLIST.md), [local recovery](RECOVERY.md)
- [Architecture](ARCHITECTURE.md), [milestones](IMPLEMENTATION_PLAN.md), [journal](DEVELOPMENT_JOURNAL.md), [project rules](AGENTS.md)
- [Phase 4 design](EXPERIMENT_PROTOCOL.md), [Phase 5 design](PHASE5_PROTOCOL.md), [data and licensing](DATASET_CARD.md)

## Directory guide

| Path | Purpose |
| --- | --- |
| src/edgevision/common | Typed contracts, geometry, accounting and emulation |
| src/edgevision/camera and server | Local replay, bounded storage, scheduling, inference and fusion |
| src/edgevision/dashboard | Six Streamlit pages, media validation, camera worker, transaction playback and scripted lessons |
| src/edgevision/evaluation and followup | Separate Phase 4 and Phase 5 measurement and analysis |
| runs/final-ui (private) | Browser captures, verified downloads, scripted records and workload summary |
| configs, scripts, tests | Settings, Windows entry points, checks and regression tests |
| requirements*.txt, .streamlit | Four dependency lists and local dashboard configuration |
| docs, data, models, runs, .venv | Private originals, inputs and manifests, weights, evidence and environment. Local only. |

Feature scope is frozen. Keep services on loopback and preserve the original evidence. No manuscript or external distribution is authorized by this release preparation.
