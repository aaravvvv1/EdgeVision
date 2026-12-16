# EdgeVision

**Feedback-Driven Selective Image Region Recovery for Bandwidth-Constrained Edge Object Detection**

B.Tech major project · 21CSP401L · 2026–2027

Can motion evidence help recover objects that a compressed preview misses, given the same byte budget and deadline as confidence-only recovery?

A camera process will retain the original frame and send a JPEG preview. A local FastAPI server will use frozen YOLO detections and motion tiles to request specific crops. The camera will return pixels from that exact frame. The server will merge detections and show which regions remain unresolved.

**Phase 2 prototype.** The camera and FastAPI server run as separate processes. The server uses scripted detections or a frozen YOLO11n on CUDA. B0, B1 and confidence-only B2 work over localhost. Motion, inspection mapping, deferred recovery, controlled network profiles and the dashboard are future work. See the [development journal](DEVELOPMENT_JOURNAL.md).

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

## Demonstrate the prototype

From the repository root in PowerShell, the first command starts and stops a temporary scripted server and runs a synthetic camera. The second verifies YOLO on the bundled Ultralytics bus sample. The third starts a local CUDA server and runs all three baselines on that same sample.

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

In terminal B run each variant. Use `--variant all` for one replay of all three configurations. Without an input the client uses a synthetic image.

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

For a fresh checkout use 64-bit CPython 3.12 (tested on 3.12.0). Confirm the first command reports 3.12. The [general pins](requirements.txt), [CUDA pins](requirements-cuda.txt) and [YOLO pins](requirements-yolo.txt) cover all 57 distributions. Keep the indexes separate. The GPU wheels require several GB of downloads.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: pip==26.3.1
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --index-url https://download.pytorch.org/whl/cu126 -r requirements-cuda.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -c requirements.txt -c requirements-cuda.txt -r requirements-yolo.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\check_cuda.py
```

The [official PyTorch version table](https://pytorch.org/get-started/previous-versions/) pairs torch 2.12.1 with torchvision 0.27.1 for Windows CUDA 12.6. This project's GPU test passed with the existing driver and the cu126 wheels. No standalone toolkit was installed.

For a local pin comparison, the following PowerShell command should print nothing.

```powershell
Compare-Object (Get-Content requirements.txt,requirements-cuda.txt,requirements-yolo.txt) (.\.venv\Scripts\python.exe -m pip freeze --all)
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
