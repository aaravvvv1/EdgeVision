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

### Phase 2 follow-up

Review B2 duplicate handling on validation frames, add deterministic bandwidth and RTT emulation, and test motion-only proposals before combining triggers. Evaluate inspection layers and optional deferred work separately. Verify the prior-art distinctions against DDS, MacEdge and ZoomPatch. Keep the live snapshot immutable and report historical metrics separately.

## 16 December 2026 · Phase 3

Accepted phase-2 dabb932 and main acbf49c were pushed separately after reviewing the history and confirming the empty private origin. Local phase-3 started from dabb932.

| Milestone | Commit | Verification |
| --- | --- | --- |
| 3A | 1c5b7f5 | 71 unit tests. The bus crop was flagged as a contained edge fragment. Five final detections remained and the crop was inconclusive. |
| 3B | 66e7706 | 90 deterministic tests. Reproducible jitter, profile changes and a known 200 ms round trip with serialization. |
| 3C | 34cccb4 | 78 unit tests, including shake and illumination sensitivity. |
| 3D | a76324e | 79 unit tests, including uncovered motion with no detector box. |
| 3E | faa5d17 | 81 unit tests. A boundary test initially failed because estimated time equaled the remaining deadline. Require positive slack. |
| 3F | 5347b60 | 102 deterministic tests with all configurations across loopback. |
| 3G | a91b2e6 | 104 tests. Empty candidate sets have undefined completion. |
| 3H | 8f24dfc | 107 tests and five scripted scenarios. Verified frozen live JSON before and after revision 1 and cache expiration. |
| Timing | 5ee23d2 | Added a slow-inference regression, stopped waiting for late GPU kernels and reduced label collisions. |
| 3I | 677a29 | Tested Streamlit with AppTest and headless Chrome. Launched independent FastAPI, replayed real video, checked tab views, corrected low contrast in dark mode and saved screenshots locally. |
| Accounting | 87a37aa | 109 deterministic tests passed. Added deferred budget and history checks. Separate CUDA model test passed. |

### Limitations observed

- One initial full-frame detector invocation took 6.23 s against a 1 s deadline. The first deadline fix rejected new work while a late kernel was still executing. One retry stopped at B1 and another logged 16 incomplete exchanges. Initializing and warming the GPU on the inference thread reduced the observed startup issue. The retained final seven-mode run still had a late A1 crop at source time 500 ms, HTTP 410. All 21 attempts are retained. Other runs are not pooled.
- The scripted fixtures check protocol behavior only. The short Ultralytics pedestrian clip has no labels here. Three sampled frames per configuration do not support an accuracy, speed or bandwidth conclusion. The application emulator does not represent a physical network.
- The first restricted dashboard test stalled without loopback. A loopback-enabled AppTest succeeded. Headless browser checks used a separate profile and explicitly waited for rendered widgets. No default browser profiles or private camera feeds were used.
- [ZoomPatch](https://www.mdpi.com/2076-3417/16/6/2934) covers adaptive PTZ scheduling for small objects. Compare its optical recapture to exact stored-frame retrieval. Prioritize testing the combined inspection and deferred-revision protocol. Full MacEdge comparison, broader literature review and supervisor confirmation remain open. No novelty claim.
