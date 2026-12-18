# Install EdgeVision v1.0.0 on Windows

Use a local, non-synced folder on a trusted laptop. The checked environment runs 64-bit CPython 3.12.0 on Windows, 16 GB RAM and an RTX 3060 Laptop GPU with 6 GB VRAM and driver 621.14. Use an existing CUDA-capable NVIDIA installation. Allow several GB for the wheels and additional space for recordings. A second full CUDA installation and a fresh-machine test were not performed.

## 1. Get the source

Sign in to GitHub with an account authorized for the private repository. Use Git Credential Manager when prompted. Keep tokens out of commands. The remote includes the accepted phase-6 checkpoint. The six-page candidate is on the local final-ui branch. Until approval use the local bundle instructions in [Recovery](RECOVERY.md) for v1.0.0. After an approved main update use the following in PowerShell.

```powershell
git clone https://github.com/aaravvvv1/EdgeVision.git
Set-Location EdgeVision
git log -1 --oneline
python --version
python -c "import struct,sys; assert sys.version_info[:2]==(3,12) and struct.calcsize('P')==8"
nvidia-smi
```

If python selects another interpreter, specify the full path to an existing 64-bit Python 3.12 executable for environment creation. Stop if CUDA is unavailable. No administrator access, execution policy change or standalone CUDA toolkit is needed for the tested setup.

## 2. Create an isolated environment once

Use the project root. These commands require a network connection for initial downloads. The four pinned lists include research and plotting dependencies. Keep CUDA wheels on their own index.

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --only-binary=:all: pip==26.3.1
& $py -m pip install --only-binary=:all: -r requirements.txt
& $py -m pip install --only-binary=:all: --index-url https://download.pytorch.org/whl/cu126 -r requirements-cuda.txt
& $py -m pip install --only-binary=:all: -c requirements.txt -c requirements-cuda.txt -r requirements-yolo.txt
& $py -m pip install --only-binary=:all: -c requirements.txt -c requirements-cuda.txt -c requirements-yolo.txt -r requirements-dashboard.txt
& $py -m pip check
Compare-Object (Get-Content requirements*.txt) (& $py -m pip freeze --all)
& $py scripts\check_cuda.py
```

Expect no pin differences. Tested torch 2.12.1+cu126, torchvision 0.27.1+cu126, Ultralytics 8.4.240, OpenCV 5.1.0.95, FastAPI 0.168.1, Uvicorn 0.57.0, Streamlit 1.68.0, NumPy 2.5.5, pandas 3.1.2, Matplotlib 3.11.2, psutil 7.2.2 and pytest 9.2.0. CPU-only YOLO is unsupported. Scripted fixtures use no CUDA inference.

## 3. Prepare local assets

Review the terms below. Skip downloading a file already restored and verify its hash. These SHA-256 values identify the reviewed downloads. Reject changed bytes.

```powershell
if (!(Test-Path models\yolo11n.pt)) {
    Invoke-WebRequest -Uri 'https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt' -OutFile models\yolo11n.pt
}
if ((Get-FileHash models\yolo11n.pt).Hash -ne '0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1') { throw 'Unexpected checkpoint' }
```

For a still image select the packaged bus.jpg. The installed wheels already include the Pillow decoder, OpenCV video backend and Streamlit controls. No further installation is needed for the redesign. Upload authorized files directly from disk using Image Analysis or Video Analysis. For the sample shortcut use data/raw/traffic.mp4. Keep personal uploads out of the source tree.

Optional environment settings apply before starting the launcher. Defaults are EDGEVISION_IMAGE_MB=20 and EDGEVISION_VIDEO_MB=100 (MiB), EDGEVISION_VIDEO_SECONDS=300 and EDGEVISION_PIXELS=20000000. Use positive integers and keep the limits conservative. The dashboard uses local session memory and the Windows user must be able to write runs/final-ui/tmp. The sample export requires an available MJPEG writer. Research Results requires the matching private runs/tables, runs/figures and runs/phase5 directories, including the inventories. To repeat the reviewed Ultralytics example where authorized, use this optional download. The file name is local and the clip shows pedestrians. Keep it out of Git.

```powershell
if (!(Test-Path data\raw\traffic.mp4)) {
    Invoke-WebRequest -Uri 'https://ultralytics.com/assets/solutions_ci_demo.mp4' -OutFile data\raw\traffic.mp4
}
if ((Get-FileHash data\raw\traffic.mp4).Hash -ne 'a8b0df3073740f808aa0aca3cff7787140837bfa24e01c934ba2cca474fd03cc') { throw 'Sample changed' }
```

## 4. Verify and run

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q tests/gpu_yolo.py
.\Start-EdgeVision.ps1
```

Open [the local dashboard](http://127.0.0.1:8501) when ready. See [controls](USER_MANUAL.md), [guided sequence](FACULTY_DEMO.md), [common faults](TROUBLESHOOTING.md) and [reproduction](REPRODUCIBILITY.md). A clone alone has no personal documents, research measurements, data or weights.

## Permissions and third-party material

- [Ultralytics licensing](https://www.ultralytics.com/license) lists coursework and research under its AGPL option and describes source disclosure expectations. Review the [AGPL v3 text](https://www.gnu.org/licenses/agpl-3.0.en.html) including conveyance and network access obligations. Keep this internal release on loopback. Confirm source availability, university authority, notices and license compatibility before distributing software or offering network access. Private repository visibility alone does not establish compliance. No paid license or project-wide ownership grant is assumed.
- Local metadata lists BSD terms for PyTorch and torchvision, MIT for FastAPI and Apache 2.0 for Streamlit and OpenCV. Preserve applicable notices and review bundled codecs, NVIDIA components, other dependencies and model terms separately if packaging. This Git tree does not redistribute those binaries.
- [MOT17](https://motchallenge.net/data/MOT17/) specifies [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) and possible additional source terms. Credit the authors, mark adaptations, respect noncommercial and share-alike conditions and see [the dataset card](DATASET_CARD.md). Treat adapted images, e.g. figure 15, accordingly. Keep the sample video and screenshots local pending separate permission. No identification or public posting of footage.
