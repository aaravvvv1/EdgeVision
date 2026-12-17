# Troubleshooting on Windows

| Symptom | Action |
| --- | --- |
| Missing .venv, imports or incompatible packages | Run the four-list comparison and pip check in [Installation](INSTALLATION_GUIDE.md). Confirm 64-bit Python 3.12 and the project interpreter. Do not install globally. |
| GPU unavailable or model warm-up fails | Check nvidia-smi, run `.\.venv\Scripts\python.exe scripts\check_cuda.py` and confirm cu126 torch and torchvision. Release GPU memory in your own other workloads. Use saved examples if CUDA remains unavailable. |
| Missing or mismatched weights | Verify the exact file and SHA-256 in [Installation](INSTALLATION_GUIDE.md). Do not load an unknown checkpoint. |
| Missing video or decoder failure | Place authorized footage directly in data/raw. Refresh the page and try a supported MP4 or the packaged bus.jpg. A still image has no adjacent-frame motion. |
| Port already in use | Check for your existing launcher. Leave other applications alone. Run `.\.venv\Scripts\python.exe scripts\launch.py --port 18000 --ui-port 18501` if both alternate ports are free. Use the address printed. |
| Server offline or a child exits | Wait for warm-up. Check `Invoke-RestMethod http://127.0.0.1:8000/health` with the matching API port. Stop your own launcher with Ctrl+C, restart, refresh and replay. A restarted worker has lost its volatile history. |
| Browser does not open | Open http://127.0.0.1:8501 manually or use the printed alternate URL. The --headless option deliberately skips auto-open. |
| PowerShell refuses the script | Use `.\.venv\Scripts\python.exe scripts\launch.py`. Leave execution policy and security settings intact. |
| No historical region | Use the same camera with deferral enabled at Start. End live work before polling. Check the offer, acknowledgement, cache, TTL, queue and remaining quota. Expiry is terminal. No replacement frame is allowed. Try scripted D and E. |
| No result, refusal or deadline failure | Review Events and Link timing. A blocked upload may send zero bytes. A late reply may cost bytes and fail delivery. HTTP 410 means the request expired. Retry in a fresh demonstration at 5 Mbps up/down, 20 ms RTT and 1000 ms. Leave research settings frozen. |
| Worker busy or slow | HTTP 503 can occur while a previous inference finishes. Let it drain. Use one browser session. A sustained outage or repeated 500 responses warrant saving the log and restarting. |
| Summary unavailable or disk error | Verify free space and write access, refresh saved evidence and use another complete record. Preserve the raw evidence and backups. Do not run regenerators in protected output directories. |
