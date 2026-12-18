# Troubleshooting on Windows

## Upload and presentation checks

- **Image rejected.** Use a nonempty, matching still JPG/JPEG, PNG or WebP below the documented limits. Animated WebP and mismatched extensions are rejected. Use Clear Image before retrying. The active filename and dimensions remain visible when the drop zone resets.
- **Missing video preview.** Browser and OpenCV decoding can differ. Check the first decoded frame. Try an authorized short H.264 MP4 with valid duration, rate and frame count. A corrupt clip may stop partway. Completed samples remain reviewable.
- **No savings percentage.** Both transmissions must finish on time. On bus.jpg try Fast Network. A zero-byte refusal is a failure. Open Network Communication for confirmed costs.
- **Waiting or old settings.** Let the in-flight call finish. Read Applied on the selected sample. Method, retention and stride changes need Replay. Stop before refresh. Refresh loses volatile records. Saved lessons are labeled separately.
- **No historical revision.** Use a fresh short run with deferral on. Poll immediately when idle. Check status and session allowance. An empty poll has no frame association. Scripted D and E show success and expiry separately.
- **No AVI.** Use Prepare annotated video after stopping. Check write access and free space. Open the downloaded file in a local MJPEG-capable player. Keep CSV and JSON when the codec is unavailable.
- **Missing studies.** Restore both private evidence directories and run the checksum verifier. Avoid editing inventories. Use [Recovery](RECOVERY.md).
- **Unexpected shutdown.** After confirming all owned processes have stopped, inspect runs/final-ui/tmp for stranded private decoder files. Preserve user inputs and measured evidence.

## Launcher and saved replay lab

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
