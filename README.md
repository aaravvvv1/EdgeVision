# EdgeVision

## Phase 5 • Inspection status and historical recovery

Run `.\.venv\Scripts\python.exe scripts\launch.py` from PowerShell at the project root. Choose **Faculty demo** for five clearly labeled synthetic protocol scenarios, or **Live replay** for local YOLO11n. The [faculty guide](FACULTY_DEMO.md), [viva notes](VIVA_TECHNICAL_GUIDE.md), [measured findings](FINAL_RESULTS.md) and [evidence and reproduction index](PROJECT_EVIDENCE.md) cover the current system.

The new experiment used one additional moving-camera sequence. Selective retention enabled more historical matches than managed full frames in both repeats and cost additional traffic and time. Live outputs remained frozen. Preserve all existing reference artifacts. The following Phase 4 analysis commands are archival instructions for a separate reproduction workspace. They would rewrite old derived results on this laptop.

## Accepted project and Phase 4 reference

**Feedback-Driven Selective Image Region Recovery for Bandwidth-Constrained Edge Object Detection**

B.Tech major project · 21CSP401L · 2026–2027

Can motion evidence help recover objects that a compressed preview misses, given the same byte budget and deadline as confidence-only recovery?

**Phase 4 controlled evaluation.** The seven-method comparison used four held MOT17 source videos and 1,680 transactions. FIFO recovered 100 missed pedestrian instances and adaptive scheduling recovered 43. The lowest-rate profile failed for every method. The dashboard below remains a separate engineering demonstration.

Start with [measured results](RESULTS_SUMMARY.md), [limitations](LIMITATIONS.md) and [reproduction commands](REPRODUCIBILITY.md). See [data and licensing](DATASET_CARD.md), [prospective protocol](EXPERIMENT_PROTOCOL.md), [scoring](EVALUATION_METHODS.md) and [prior work](RESEARCH_NOVELTY.md).

To regenerate the held tables and figures from the recorded local files, use PowerShell at the workspace root.

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py -m edgevision.evaluation.analysis
& $py -m edgevision.evaluation.history_analysis
& $py -m edgevision.evaluation.audit
& $py -m edgevision.evaluation.figures
```

The private Git repository excludes data, runs, models, environments and academic documents. A fresh checkout needs local assets before scoring. The lowest latency figures on dropped frames measure early rejection only.

## Launch on this Windows laptop

From the repository root use PowerShell. The existing environment needs no activation. This starts the GPU server and opens Streamlit. Stop both with Ctrl+C in the launcher terminal.

```powershell
.\Start-EdgeVision.ps1
```

If script execution is restricted, use the equivalent command below. Open [the console](http://127.0.0.1:8501) after startup if needed.

```powershell
.\.venv\Scripts\python.exe scripts\launch.py
```

Choose an authorized clip from data/raw or the bundled bus sample. Select a configuration and press Start. Pause, resume or stop between frames. A replay starts a new camera namespace. Link and encoding controls apply to subsequent transactions. Use stride 15 with the 30 FPS sample for half-second source intervals. For historical work enable deferral before replay, lower the budget enough to skip some candidates, stop live traffic, restore link capacity and use **History → Poll historical queue** before cache expiry. Each click handles at most one job. A historical result is separate from the selected live frame.

## Phase 3 commands

Run each demonstration separately. The synthetic scenarios cover conventional recovery, motion-only proposals, a skipped region, recovery after link restoration and an expired original. The GPU video command runs seven variants for three samples using 2 Mbps up, 5 Mbps down, 20 ms RTT and a 1,000 ms live deadline. A nonzero exit may indicate a missed transaction. Keep its JSON.

```powershell
.\.venv\Scripts\python.exe scripts\demo.py --scenarios
.\.venv\Scripts\python.exe scripts\demo.py --yolo --video
Get-ChildItem .\runs -Recurse -Filter summary.json
Get-ChildItem .\runs -Recurse -Filter inspection.png
```

For manual startup use the following commands in **separate** terminals from the root. Skip server and dashboard startup when the launcher is running.

```powershell
# Terminal A
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m edgevision.server.server --yolo --port 8000

# Terminal B
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m streamlit run src\edgevision\dashboard\app.py --server.address 127.0.0.1 --server.port 8501

# Terminal C, independent camera
$env:PYTHONPATH = "src"
foreach ($mode in "B0","B1","B2","P","A1","A2","A3") {
    .\.venv\Scripts\python.exe -m edgevision.camera.camera --input data/raw/traffic.mp4 --variant $mode --limit 3 --stride 15 --fps 2 --up 2 --down 5 --rtt 20 --deadline 1000 --budget 600000
}
```

Use `--variant all` to compare the same decoded pixels within one replay. Options include `--no-map`, `--motion-threshold 24`, `--jitter 5`, `--processing-ms 600`, `--communication-ms 800`, `--deferred --deferred-budget 500000`. The CLI polls after live replay. Default replay without an input uses a synthetic frame. Open inspection.png, motion.png, comparison.png, summary.json and history-*.json in the printed folders. Intermediate results may contain identifiable people. Never commit them.

The local 62-frame example is the [Ultralytics tracking example](https://docs.ultralytics.com/modes/), stored as data/raw/traffic.mp4. It is a pedestrian scene. A fresh checkout can obtain it once for local demo use as follows.

```powershell
Invoke-WebRequest -UseBasicParsing -Uri 'https://ultralytics.com/assets/solutions_ci_demo.mp4' -OutFile data/raw/traffic.mp4
if ((Get-FileHash data/raw/traffic.mp4).Hash -ne 'a8b0df3073740f808aa0aca3cff7787140837bfa24e01c934ba2cca474fd03cc') { throw 'Sample differs from the reviewed clip' }
```

## Start here

1. Read [ARCHITECTURE.md](ARCHITECTURE.md) for the protocol, module boundaries and measurement rules.
2. Use [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for acceptance tests, open decisions and milestones.
3. Follow [AGENTS.md](AGENTS.md) when contributing.

| Path | Intended contents |
| --- | --- |
| `docs/` | Six private academic originals on the authoring laptop. The Technical Project Briefing governs implementation. |
| `src/edgevision/` | Camera, server, common contracts, evaluation and dashboard modules |
| `configs/`, `scripts/` | Reproducible settings and local entry points |
| `tests/` | Unit tests, HTTP integration tests and small synthetic fixtures |
| `data/` | Local raw sequences, annotations and split manifests, all ignored |
| `models/`, `runs/` | Local weights and generated run artifacts |

## Run the existing environment

Use PowerShell in the repository root. Activation is optional. These commands use only the project interpreter.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\check_cuda.py
```

The deterministic suite uses synthetic images, local video, a fake clock and an independent Uvicorn subprocess. Allow loopback connections. The CUDA script checks a matrix product and torchvision NMS. Run the real model test separately.

## Additional image checks

From the repository root in PowerShell, the first command starts and stops a temporary scripted server and runs a synthetic camera. The second verifies YOLO on the bundled Ultralytics bus sample. The third starts a local CUDA server and runs all seven configurations on that same sample.

```powershell
.\.venv\Scripts\python.exe scripts\demo.py
.\.venv\Scripts\python.exe -m pytest -q tests\gpu_yolo.py
.\.venv\Scripts\python.exe scripts\demo.py --yolo
Get-ChildItem .\runs -Recurse -Filter comparison.png
```

Each invocation prints the output folders. Under `runs/cam-<uuid>/<frame>-<variant>/`, inspect `comparison.png`, `summary.json`, `original.png` and `preview.jpg` (full JPEG in B0). Each returned crop also has a raw JPEG and a detections PNG. Local outputs may contain recognizable people. Keep them private. Health checks and visualization run outside the measured exchange.

### Manual two-terminal mode

Start in the project root in both terminals. Optional activation uses `.\.venv\Scripts\Activate.ps1`. All commands below work without activation.

In terminal A start the loopback server. Omit `--yolo` for scripted mode. Stop with Ctrl+C.

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m edgevision.server.server --yolo --port 8000 --candidate 0.10 --accept 0.50 --iou 0.50 --padding 0.15 --deadline-ms 5000 --budget 600000 --crop-cap 100000 --max-regions 4
```

In terminal B run each variant. Use `--variant all` for one replay of all seven configurations. Without an input the client uses a synthetic image.

```powershell
$env:PYTHONPATH = "src"
$sample = ".\.venv\Lib\site-packages\ultralytics\assets\bus.jpg"
.\.venv\Scripts\python.exe -m edgevision.camera.camera --input $sample --variant B0
.\.venv\Scripts\python.exe -m edgevision.camera.camera --input $sample --variant B1
.\.venv\Scripts\python.exe -m edgevision.camera.camera --input $sample --variant B2 --side 480 --quality 45 --high 95
```

For authorized local video, substitute your clip path. Replay is sequential and may run slower than the requested rate when processing is slow.

```powershell
.\.venv\Scripts\python.exe -m edgevision.camera.camera --input .\data\raw\clip.mp4 --variant B2 --limit 10 --stride 2 --fps 2
```

The thresholds and caps are demonstration defaults. Keep them fixed for the sample. A later validation split must determine experiment settings. A recovered region means a crop detection survived fusion. Inspect partial-object duplicates before interpreting this as an improvement.

## Recreate on Windows x64

For a fresh checkout use 64-bit CPython 3.12 (tested on 3.12.0). Confirm the first command reports 3.12. The [general pins](requirements.txt), [CUDA pins](requirements-cuda.txt), [YOLO pins](requirements-yolo.txt) and [dashboard pins](requirements-dashboard.txt) cover all 72 distributions. Keep the indexes separate. The GPU wheels require several GB of downloads.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: pip==26.3.1
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --index-url https://download.pytorch.org/whl/cu126 -r requirements-cuda.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -c requirements.txt -c requirements-cuda.txt -r requirements-yolo.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -c requirements.txt -c requirements-cuda.txt -c requirements-yolo.txt -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\check_cuda.py
```

The [official PyTorch version table](https://pytorch.org/get-started/previous-versions/) pairs torch 2.12.1 with torchvision 0.27.1 for Windows CUDA 12.6. This project's GPU test passed with the existing driver and the cu126 wheels. No standalone toolkit was installed.

For a local pin comparison, the following PowerShell command should print nothing.

```powershell
Compare-Object (Get-Content requirements.txt,requirements-cuda.txt,requirements-yolo.txt,requirements-dashboard.txt) (.\.venv\Scripts\python.exe -m pip freeze --all)
```

### Local model

Use only the [official YOLO11 nano detection checkpoint](https://github.com/ultralytics/assets/releases/tag/v8.3.0). Download once on a fresh clone. The server checks SHA-256 before loading. The checksum below was computed locally on the official download.

```powershell
Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt' -OutFile .\models\yolo11n.pt
if ((Get-FileHash .\models\yolo11n.pt -Algorithm SHA256).Hash -ne '0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1') { throw 'Unexpected checkpoint' }
```

Ultralytics 8.4.240 declares AGPL-3.0. See [YOLO11 documentation](https://docs.ultralytics.com/models/yolo11/) and [Ultralytics licensing](https://www.ultralytics.com/license). This prototype uses the local research setup. Review licensing obligations before redistribution, hosted access or publication. The repository contains neither the weights nor the sample image.

## Phase 0 base environment audit — 16 December 2026

This snapshot describes the accessible base environment. It is not a dependency lock.

| Check | Observation |
| --- | --- |
| Host | Windows build 26300, 15.73 GiB usable physical RAM, approximately 91.9 GiB free on C at inspection |
| Python | `python` runs 64-bit CPython 3.12.0 with pip and venv. `py -0p` found no registered versions. The briefing's example uses 3.11. |
| Git | 2.48.1.windows.1, local branch `main` |
| GPU | RTX 3060 Laptop GPU, 6144 MiB VRAM, driver 621.14. NVIDIA reports CUDA UMD 13.5. Toolkit installation was not established. |
| Inference | PyTorch 2.6.0+cpu, CUDA unavailable to PyTorch. No project weights. |
| Available globally | NumPy 1.26.4, OpenCV 4.11.0, requests 2.32.3, pandas 2.2.3, matplotlib 3.10.1, Streamlit 1.53.1 |
| Missing globally | FastAPI, Uvicorn, python-multipart, Ultralytics, torchvision, pytest and optional pycocotools |

Three OpenCV distributions share the base environment. Use only one compatible OpenCV distribution in the project environment. OpenCV, NumPy and PyTorch imports were checked. Other packages were inventoried by metadata or module discovery.

Keep the base installation separate. The project uses only one OpenCV wheel.
