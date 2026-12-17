"""Read protected measurements. Rebuild derived files only in a disposable workspace."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
INVENTORIES = {
    "runs/evidence.sha256": "d41957ddbad272737c5145f99543cef393ae05f2bd7a92500498111d0a1f1016",
    "runs/phase5/reference.json": "412d2c9a94e3bb3a5c879e0eb1897ce8f92f15be8b65b6146013689d39633763",
    "runs/phase5/evidence.sha256": "3b1ac3a0b61ef6504a00d8c9aa32a03af35735c5b596e58e042cc7f0aae0c226",
    "data/splits/mot13.json": "6e82d609e99cb29bb410d91b2fa785305078790cdef337a6ba6b17fd68126de9",
}


def verify(file, expected):
    if sha256(file.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {file.name}")


def inputs():
    for name, expected in INVENTORIES.items():
        file = ROOT / name
        verify(file, expected)
        data = file.read_text(encoding="utf8")
        if file.suffix == ".sha256":
            entries = {p: h for h, p in (line.split("  ") for line in data.splitlines())}
        elif name.endswith("mot13.json"):
            entries = json.loads(data)["sha256"]
        else:
            entries = json.loads(data)
        for path, checksum in entries.items():
            verify(ROOT / path, checksum)
            yield Path(path)
        print(name, len(entries), "verified", flush=True)
    yield Path("data/splits/mot13.json")
    for name, checksum in json.loads((ROOT / "data/splits/mot.json").read_text())["sha256"].items():
        verify(ROOT / name, checksum)
        yield Path(name)


def rebuild(work):
    for path in set(inputs()):
        if path.parts[0] in ("docs", "src") or path.suffix in (".csv", ".svg", ".png"):
            continue
        if path.name == "audit.json":
            continue
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, work / path)
    for module in ("evaluation.metrics", "evaluation.analysis", "evaluation.history_analysis",
                   "evaluation.audit", "evaluation.figures", "followup.scheduler_review", "followup.report"):
        print("Rebuilding", module, flush=True)
        subprocess.run([sys.executable, "-m", "edgevision." + module], cwd=work, check=True,
                       stdout=subprocess.DEVNULL, env=dict(os.environ, PYTHONPATH=str(ROOT / "src"),
                                                         MPLCONFIGDIR=str(work / "mpl")))
    for folder in ("runs/tables", "runs/figures", "runs/phase5/derived"):
        files = sorted(p for p in (ROOT / folder).iterdir() if p.is_file())
        if not files:
            raise ValueError("Missing reference outputs")
        for original in files:
            fresh = work / folder / original.name
            if original.suffix == ".svg":
                # Generated SVG timestamps and internal element IDs vary.
                ElementTree.parse(fresh)
            else:
                verify(fresh, sha256(original.read_bytes()).hexdigest())
        print(folder, len(files), "checked including", sum(p.suffix == ".svg" for p in files),
              "parsed SVGs", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "runs") as folder:
        rebuild(Path(folder))
