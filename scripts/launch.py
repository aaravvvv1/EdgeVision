"""Start only the local EdgeVision services and supervise their process trees."""
import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def preflight(ports):
    if len(set(ports)) != 2 or not all(1024 <= p <= 65535 for p in ports):
        raise RuntimeError("Choose two different ports between 1024 and 65535.")
    if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve() or sys.version_info[:2] != (3, 12):
        raise RuntimeError(r"Use .\.venv\Scripts\python.exe from a Python 3.12 environment.")
    for name in ("src/edgevision/server/server.py", "src/edgevision/dashboard/app.py",
                 "src/edgevision/dashboard/request.svg", "src/edgevision/dashboard/theme.css",
                 "models/yolo11n.pt", ".streamlit/config.toml"):
        if not (ROOT / name).is_file():
            raise RuntimeError(f"Missing {name}. See INSTALLATION_GUIDE.md.")
    for port in ports:
        with socket.socket() as test:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                test.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            try:
                test.bind(("127.0.0.1", port))
            except OSError as exc:
                raise RuntimeError(f"Port {port} unavailable. Check for another session.") from exc


def wait_ready(children, url, api):
    import requests
    import psutil
    with requests.Session() as http:
        http.trust_env = False
        until = time.monotonic() + 180
        while time.monotonic() < until:
            if any(p.poll() is not None for p in children):
                raise RuntimeError("Service exited. Check CUDA support, model checksum and ports above.")
            try:
                response = http.get(url, timeout=1, allow_redirects=False)
                if response.status_code == 200:
                    if not api and response.text.strip() == "ok":
                        return
                    if api:
                        info = response.json()
                        child = psutil.Process(children[0].pid)
                        owned = [p.pid for p in [child, *child.children(recursive=True)]]
                        if (not isinstance(info, dict) or info.get("pid") not in owned
                                or info.get("detector", {}).get("tensor_device") != "cuda:0"):
                            raise RuntimeError("Expected the local CUDA worker. Check the API port and GPU.")
                        print("YOLO11n ready on", info["detector"]["device"], flush=True)
                        return
            except requests.RequestException:
                pass
            time.sleep(.3)
    raise RuntimeError(f"Readiness timeout at {url}. See TROUBLESHOOTING.md.")


def shutdown(children):
    """A Windows venv can put a redirector between Popen and the worker."""
    import psutil
    for child in reversed(children):
        if child.poll() is not None:
            continue
        try:
            root = psutil.Process(child.pid)
            owned = [root, *root.children(recursive=True)]
            for process in reversed(owned):
                try:
                    process.terminate()
                except psutil.NoSuchProcess:
                    pass
            _, pending = psutil.wait_procs(owned, timeout=5)
            for process in pending:
                process.kill()
        except psutil.NoSuchProcess:
            pass
        child.wait(timeout=10)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true", help="do not open a browser")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--ui-port", type=int, default=8501)
    args = parser.parse_args()
    preflight((args.port, args.ui_port))
    ui = f"http://127.0.0.1:{args.ui_port}"
    import psutil  # Verify both supervisor dependencies before spawning either service.
    import requests
    env = dict(os.environ, EDGEVISION_PORT=str(args.port), PYTHONPATH=str(ROOT / "src"),
               STREAMLIT_BROWSER_GATHER_USAGE_STATS="false")
    children = []
    try:
        services = [
            (["edgevision.server.server", "--yolo", "--port", str(args.port)], f"http://127.0.0.1:{args.port}/health"),
            (["streamlit", "run", "src/edgevision/dashboard/app.py", "--server.headless=true",
              "--server.address=127.0.0.1", f"--server.port={args.ui_port}", "--server.fileWatcherType=none"],
             ui + "/_stcore/health")
        ]
        for index, (command, check) in enumerate(services):
            print("Starting CUDA detector and warm-up..." if not index else "Starting dashboard...", flush=True)
            children.append(subprocess.Popen([sys.executable, "-m", *command], env=env, cwd=ROOT))
            wait_ready(children, check, api=index == 0)
        print(f"EdgeVision ready at {ui}  |  Ctrl+C to stop both services.", flush=True)
        if not args.headless:
            try:
                if not webbrowser.open(ui):
                    print("Open the address above manually.")
            except (OSError, webbrowser.Error):
                print("Open the address above manually.")
        while all(p.poll() is None for p in children):
            time.sleep(.5)
        raise RuntimeError("A service stopped unexpectedly. Restart EdgeVision.")
    except KeyboardInterrupt:
        pass
    finally:
        # Give console Ctrl+C handlers time to finish before the fallback cleanup.
        for child in children:
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
        shutdown(children)
        print("EdgeVision services stopped.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (ImportError, RuntimeError, OSError) as error:
        raise SystemExit(f"EdgeVision startup or service error: {error}") from None
