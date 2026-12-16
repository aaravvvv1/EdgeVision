"""Launch the two local services. Ctrl+C closes both child processes."""

import os
import subprocess
import sys
import time
import webbrowser

import requests


def main():
    env = dict(os.environ, PYTHONPATH="src", STREAMLIT_BROWSER_GATHER_USAGE_STATS="false")
    python = [sys.executable, "-m"]
    children = []
    try:
        for command, check in [
            (["edgevision.server.server", "--yolo"], "http://127.0.0.1:8000/health"),
            (["streamlit", "run", "src/edgevision/dashboard/app.py", "--server.headless=true",
              "--server.address=127.0.0.1", "--server.port=8501", "--server.fileWatcherType=none"],
             "http://127.0.0.1:8501/_stcore/health")
        ]:
            child = subprocess.Popen(python+command, env=env)
            children.append(child)
            for _ in range(120):
                if child.poll() is not None:
                    raise RuntimeError("Server stopped. Check ports 8000 and 8501.")
                try:
                    if requests.get(check, timeout=1).ok:
                        break
                except requests.RequestException:
                    pass
                time.sleep(.5)
            else:
                raise RuntimeError("startup timeout")
        print("EdgeVision ready at http://127.0.0.1:8501", flush=True)
        if "--headless" not in sys.argv:
            webbrowser.open("http://127.0.0.1:8501")
        while all(p.poll() is None for p in children):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        for p in reversed(children):
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=10)


if __name__ == "__main__":
    main()
