# EdgeVision development journal

## 16 December 2026 · Phase 2

The accepted starting point was `acbf49c` on main. Inspected the private origin before development. It advertised no refs. Created phase-2 locally. All six academic document hashes matched the Phase 0 inventory after development.

| Local revision | Work and verification |
| --- | --- |
| `774208d` | Added exact-frame FIFO storage, immutable pixel copies, local replay, preview and native crops. Recorded future map and deferred-recovery boundaries. 68 tests passed including the original 63. |
| `2499278` | Scripted loopback transaction, class-aware fusion and region ledger. 76 tests passed. Separate Uvicorn process and Python client used real HTTP. |
| `0dadc1c` | Integrated checksum-verified YOLO11n, B0/B1/B2, PNG summaries and per-message accounting. 83 deterministic tests passed in 2.53 s. The separate GPU test passed in 3.83 s. pip check passed and 57 installed distributions matched their pins. |

### Issues and resolutions

- Six localhost tests initially timed out under the restricted network sandbox. Running the same two processes with loopback access resolved the startup failure.
- Geometry clipping returned integral coordinates as floats. Convert them back to native integers before serializing crop detections.
- The Windows monotonic clock exposed a 15.625 ms step. Replaced it in the live path with the local performance counter and verified dispatch-to-handler intervals across processes. This assumption is limited to one host.
- The bundled bus sample produced an uncertain skateboard proposal around a shoe. The crop classified the shoe area as a person inside an existing person box. Class-wise IoU suppression retained the small box. The protocol recorded a recovered region. Visual review suggests a partial-object duplicate. No accuracy benefit is established. Preserve this failure for later validation.
- The live controller checks actual byte caps and time remaining. No bandwidth predictor, motion trigger, map renderer or deferred queue is active. The journal reports software checks only. Keep measured run artifacts out of Git.

### Next review

Review B2 duplicate handling on validation frames, add deterministic bandwidth and RTT emulation, and test motion-only proposals before combining triggers. Evaluate inspection layers and optional deferred work separately. Verify the prior-art distinctions against DDS, MacEdge and ZoomPatch. Keep the live snapshot immutable and report historical metrics separately.
