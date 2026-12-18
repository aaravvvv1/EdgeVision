# EdgeVision development journal

## 18 December 2026 · Final application candidate

Started from the accepted Phase 6 branch at be24b3f. Preserved its verified backup and research records. Confirmed private origin, six remote branches, main ancestry and absence of an existing release tag. Continued on final-ui in six milestones spanning navigation, images, video, HTTP visualization, guided lessons with research results and final verification. No study changes or new runtime dependencies.

Kept uploaded media in session memory apart from private codec temporaries. The earlier saved replay lab remains available. Playback reads completed transaction records because messages are published after each camera call. Only frame-associated historical polls enter frame totals. Empty polls remain visible as session costs. The image comparison reuses decoded pixels and withholds percentages for missed deliveries.

During Chrome checks a 2 Mbps B0 upload exceeded the allowance. The recommended 5 Mbps comparison delivered all four attempts. Corrected native scaling on reduced review frames, restored controls through remembered defaults, separated unassigned polls and refreshed post-poll totals. The scripted network view initially expected the synthetic flag inside the sample. It now marks the recording explicitly. Added all five lesson-to-network regressions and repeated D, a custom upload, navigation and deferred video recovery in Chrome.

The full suite and a separate CUDA inference check passed. Camera/server counters reconciled across seven modes. See [acceptance](RELEASE_CHECKLIST.md) and [measured examples](PROJECT_EVIDENCE.md). Keep final-ui private and local until approved. Freeze features. The proposed title still needs supervisor review.

## 18 December 2026 · Phase 6 recovery check

Resumed at the clean release commit 00d4c0a with the private files, Git bundle and inventory already present. The verification receipt was missing. A test clone reproduced a Windows checkout mismatch in the one-byte evaluation .gitkeep file. Its protected SHA-256 covers one LF. Added a scoped Git attribute to prevent CRLF conversion on checkout. The original file, evidence inventories, application, tests and settings stayed unchanged. The existing software and GPU results therefore still apply.

The backup procedure retains the previous bundle and inventory under prior-00d4c0a, reuses the private files and verifies the corrected clone against the original guard. The post-commit verification record belongs in VERIFIED.json beside the bundle. Check its commit against the release tip before restoration. The pending publication gates remain unchanged.

## 17 December 2026 · Phase 6 · v1.0.0

After the connector returned 404, authenticated GitHub metadata confirmed the private repository. The reviewed branch was clean, tracked assets and history were scanned and only phase-5 was pushed at faef6f2f5adc901754f3b099888e2eab055686cc. Created local phase-6 there. No merge or tag.

- Audited source and entry points for exact identity, bounds, expiry, errors, accounting, deadlines, resource ownership and UI session state. The server rejects conflicting and duplicate exchanges within retention, limits transaction and job counts and uses a single worker. A timed-out kernel may finish late. Research collectors depend on the measured subset and shared monotonic clock. The formal evaluator and follow-up analyses remain unchanged.
- 810462d fixed working-directory dependence, readiness checks, occupied ports, shutdown handling, diagnostic identity and control read bounds. Made saved summaries atomic, guarded narrow image rendering and image-write failures, distinguished actual transport from prepared crops and limited historical controls to the matching camera. Scripted A displays the transmitted JPEGs. Older summaries can lack per-region cost. Preserve that uncertainty.
- The existing 8000/8501 session stayed up. Used 18000/18501. Three launch cycles stopped with Ctrl+C. The test shell reports interruption exit 1, including clean child shutdown. The first session logged Windows connection-reset callbacks after browser disconnects. Subsequent stops showed orderly shutdown. Listener and worker checks showed no test orphans. Early browser automation attempts misread the dropdown and tab elements or encountered terminal encoding issues. Verified two new files per letter after correcting the test harness, plus actual video playback in Chrome.
- 06d0cde isolates analysis regeneration and supplies the bounded workload. See [the recorded measures](RELEASE_CHECKLIST.md). The ten-minute run includes a generic historical failure. af3bcbc explicitly distinguishes historical inference timeouts. No retroactive attribution was made. The Phase 4 reliability and Phase 5 block files contain zero processing-failed outcomes. All 1,160 available held diagnostic keys, 288 independent and 24 validation keys matched. These changes can affect invalid exchanges or prospective timing. They do not change the recorded measurements.
- The first full pass was 143 tests in 29.69 s. The added timeout regression brought the final run to 144 in 22.71 s. The separate GPU check passed in 11.28 s. All 72 pins matched, pip check passed. Checked the model and demonstration clip digests. Preserved the protected originals and both inventories. No software installation, paid service, new research study or manuscript.

The original guard hashes CRLF for configs/frozen.json and LF for the evaluation Python files. Scoped Git line-ending attributes preserve these bytes on a new clone without changing measurement files.

[Release notes](CHANGELOG.md) and [recovery procedure](RECOVERY.md) close the engineering work. The local bundle and verification receipt are generated after the final commit. Any final remote action needs fresh approval.

## 17 December 2026 · Phase 5

GitHub connector returned 404. Direct authenticated GitHub metadata confirmed the private origin. Pushed only phase-4 at c99c0a27a02ac15268e001e504e9e9b829a1bbf1. Verified all four remote refs and started phase-5 from that commit. Protected 175 original JSON files and a wider 236-file inventory, SHA-256 412d2c9a94e3bb3a5c879e0eb1897ce8f92f15be8b65b6146013689d39633763.

- 2accbf7 added the exact region store, post-live exchanges and managed queue. 135 tests passed before guided lessons. Committed the [design](PHASE5_PROTOCOL.md) before fetching the unused MOT17-13 training subset. Validation used only 02 and 10 for scheduler diagnosis.
- f66af80 recorded the trial collector after validation. The independent snapshot names this commit. Four validation blocks and 24 independent blocks completed. Two budget-limited region jobs stayed pending. Avoid treating repeated frames as additional independent sources. No scheduler tuning followed.
- 68d8e40 added the console, scripted examples, analysis and pressure checks. Tightened the FIFO watermark validation after collection to reject impossible future indices before pruning. This leaves all valid recorded messages unchanged. The dashboard test first failed because the Streamlit script path was resolved relative to the test. It then caught a variable that shadowed the Events tab. Both issues were fixed. Headless captures initially selected the same scenario repeatedly. Verified six distinct images after selecting the real dropdown options and captured a fresh five-frame CUDA replay.
- Final verification used 138 deterministic tests in 27.80 s and one CUDA test in 18.11 s. No skips. pip check and all four pin lists passed. Synthetic pressure ran for 120 frames. Additional GPU pressure ran for 96 validation frames with 93 timely and two HTTP 410 errors. Peak camera storage in that replay was one 6,220,800-byte original plus 1,573,260 region bytes. The 24 competing diagnostic probes accounted for 4,031 extra bytes, outside 293,266 historical bytes. Service processes were stopped after verification.

The [faculty findings](FINAL_RESULTS.md) report additional storage, admission-rate and deadline trade-offs. Neither the engineering work nor the new sequence establishes a general advantage. Remain local pending permission.

## 16 December 2026 · Phase 4

Verified the private origin and reviewed history and exclusions. The approved phase-3 ref on GitHub matched ee0b3e00fc61f5b2474933b4e419229045a6137a after a normal push. Main and phase-2 stayed unchanged. Started local phase-4 from this exact revision.

### Audit and changes

- Verified cache identity includes camera, frame and admission. Originals are immutable copies, bounded by count, bytes and TTL. The eight-frame cap really does evict before 15 s. Keep the cap and measure that failure.
- Examined confidence, tile coverage, motion components, overlap merging, crop restoration and containment/NMS. Motion area limits apply to motion candidates. All labels can trigger requests. Only person labels are scored. No heuristic was changed to favor P. Exposed the existing JPEG intercept and rejected reversed area intervals.
- Reviewed adaptive estimates, reservations, serialized costs, actual caps and failure accounting. The Phase 3 final POST acknowledged processing while only GET exposed predictions. Added evaluation-only inline delivery, separate client and server flags, wait timestamps and full return pacing including overrun. Previously a rejected downlink allowance could abort before waiting. An infeasible upload still does not dispatch. The audit separates offered from actual bytes.
- A received crop that timed out in inference could appear as a communication failure. Retain its expiration when receipt is known. Unseen uploads with a client error retain the communication layer. Two oversized reports in held B2/A3 remain explicitly identified in the ledger. Status layers are diagnostic.
- Checked worker warm-up, CUDA synchronization, lock-held inference, link changes, queue bounds, leases, retry policy and append-only revisions. Added health fields for live activity, pending jobs, retained records, actual server PID and allocated tensors. The Windows Python launcher PID differed from the Uvicorn PID in the pilot. Only subsequent process samples are used.
- Fresh camera namespaces reset temporal and cache state. Shared loaded GPU weights stay frozen. Approval for phase-4 upload remains outstanding. No merge or Phase 5 work.

### Evidence log

| Stage | Evidence |
| --- | --- |
| add3a67 | 112 tests. Synthetic pacing 96 directions, excess 0.093–1.064 ms, median 0.466. Official range download and CRC checks, 396 files and split manifest. |
| 4e536bb | Pilot 22 of 28 timely. Four full uploads blocked and two HTTP 410 responses. Actual POST body checks passed. Calibration used 32 validation frames twice. Defaults had 22 timely vs 12. Actual JPEG minus estimate averaged −1,107 bytes on 63 uploads vs +148 on 67. Median crop handler 42.43 vs 43.14 ms. |
| c756068 | Eleven evaluator checks passed. Defaults retained using validation F1. Locked protocol, scoring and profiles. Held 112 complete blocks. All unavailable attempts retained. |
| e616d31 | Added frame, sequence, paired and historical analysis. Corrected a pandas gt method-name collision observed on pilot data. Ran 72 stress frames, 24 map trials, 96 history-arm frames and an extra 120 B1 validation checks. |
| Report milestone | Verified six additional in-flight history overlaps, 2,403 held exchanges, all 15 PNG/SVG pairs, 127 deterministic tests in 8.22 s and one GPU test in 11.46 s. The initial Matplotlib font cache was unwritable outside the project. Redirected it under runs. pip check passed. All four pin lists matched. |

The final raw JSON inventory covers 175 records in runs/evidence.sha256. Its Windows file SHA-256 is d41957ddbad272737c5145f99543cef393ae05f2bd7a92500498111d0a1f1016. Rechecked the six original hashes within this turn. See [measured results](RESULTS_SUMMARY.md), [limits](LIMITATIONS.md) and [commands](REPRODUCIBILITY.md). The data disfavor the adaptive ranking on these videos. Preserve the negative results.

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
