"""Launch a temporary loopback server and independent camera CLI from the repo root."""

import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import requests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--yolo", action="store_true")
    parser.add_argument("--scenarios", action="store_true")
    parser.add_argument("--video", action="store_true")
    args = parser.parse_args()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, PYTHONPATH="src")
    base = [sys.executable, "-m"]
    server = base + ["edgevision.server.server", "--port", str(port)]
    camera = base + ["edgevision.camera.camera", "--port", str(port)]
    if args.yolo:
        server.append("--yolo")
        sample = Path(sys.prefix) / "Lib/site-packages/ultralytics/assets/bus.jpg"
        camera.extend(["--variant", "all", "--input", str(sample)])
    if args.scenarios:
        camera = [sys.executable, "scripts/scenarios.py", str(port)]
    if args.video:
        if not args.yolo:
            parser.error("--video requires --yolo")
        camera = base + ["edgevision.camera.camera", "--port", str(port), "--variant","all",
                         "--input","data/raw/traffic.mp4","--limit","3","--stride","15",
                         "--up","2","--down","5","--rtt","20","--deadline","1000"]
    proc = subprocess.Popen(server, env=env)
    try:
        with requests.Session() as session:
            session.trust_env = False
            for _ in range(300):
                if proc.poll() is not None:
                    raise RuntimeError("server failed to start")
                try:
                    session.get(f"http://127.0.0.1:{port}/health", timeout=1).raise_for_status()
                    break
                except requests.ConnectionError:
                    time.sleep(.25)
            else:
                raise TimeoutError("server startup")
        subprocess.run(camera, env=env, check=True)
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    main()
