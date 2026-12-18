# EdgeVision implementation plan

## Faculty usability pass · 19 December 2026

- [x] Preserve final-ui at 5a2cfbc and work separately on codex/faculty-demo.
- [x] Explain the road example, camera-initiated exchanges and storage difference. Keep technical evidence expandable.
- [x] Reuse the real image comparison, sampled video, scripted A–E and checksum-verified studies. Make the same D transaction span eviction and historical review.
- [x] Check the full test suite, actual CUDA inference, browser presentation, refusals, evidence hashes and source boundaries. See [current verification](PROJECT_EVIDENCE.md).
- [ ] Obtain separate owner approval before any publication, release or merge. No research rerun or change in academic scope.

## Final application milestone · 18 December 2026

Accepted starting point be24b3f on phase-6. The full candidate is local on final-ui. No new research phase.

- [x] Six navigation pages, application status, operator guidance and saved replay access.
- [x] Validate custom images, perform real camera exchanges, compare the same pixels, explain region outcomes and verify exports.
- [x] Validate uploaded clips, sample at bounded rates, update settings between admissions, replay, stop, inspect motion, poll and decode the annotated export.
- [x] Show real directions, timings and application bytes, filter recorded messages and verify the camera ledger against server counts.
- [x] Run scripted A–E and verify both research pages against protected tables and graphs.
- [x] Full tests, opt-in GPU check, real browser journeys, repeated workload, dependency comparison, updated guides and release review. See [acceptance](RELEASE_CHECKLIST.md).
- The post-commit restore receipt is external to the bundle. Check both backup layers using [Recovery](RECOVERY.md).
- [ ] Only after explicit approval, publish the reviewed branch and separately authorize main, tag and release operations. Keep v1.0.0 reserved. Supervisor approval of the proposed title and later academic writing remain separate.

## Phase 6 · 17 December 2026 · Final engineering freeze

- [x] Preserve history. Verify private origin and push only accepted phase-5 at faef6f2. Branch phase-6 locally.
- [x] Audit the fixed scope, correct lifecycle, status, identity and failure reporting. Leave the detector, scheduling policies, scoring and frozen configurations unchanged.
- [x] Exercise all seven modes, five scripted scenarios twice in fresh browser sessions, real video, dynamic links, contention, expiry, unavailable server and repeated launch/stop. Verify bounded operation for at least ten minutes.
- [x] Run deterministic and CUDA tests, dependency checks and isolated evidence regeneration. Document operation, viva roles, licensing, recovery and release gates.
- [ ] Owner approval for fast-forward, remote publication and tag. Verify remote ancestry again immediately before any approved operation.

The [acceptance record](RELEASE_CHECKLIST.md) supersedes earlier milestones and upload gates below, which are historical. Software development stops at this scope. The supervisor's title decision and academic write-up remain separate.

The dates follow the briefing's tentative academic schedule. Phase 4 was accepted and pushed separately at c99c0a2. Phase 5 was executed locally on 17 December 2026. External publication and the manuscript remain outside the current authorization.

## Phase 0 · 16 December 2026 · Workspace and design

- Inventory the workspace, read the six originals including tables and slides, and check the shared architecture diagram.
- Audit the host and dependencies, initialize local Git, create the directory layout and document protocol decisions.
- Verify SHA-256 hashes of all six originals against the starting inventory, check Git exclusions and validate documentation links. See [Installation](INSTALLATION_GUIDE.md) for the tested host and pins.

## Phase 1 · December 2026 · Environment and contracts

### Verified on 16 December 2026

- Created an isolated CPython 3.12.0 environment. Added the CUDA pair in Phase 1 at the user's request. Recorded 39 installed distributions across two exact pin files. pip check passed. PyPI resolved the non-CUDA pins independently in a clean-environment dry run.
- Verified torch 2.12.1+cu126 and torchvision 0.27.1+cu126 on the RTX 3060 Laptop GPU. The CUDA matrix product returned [[5, 11], [11, 25]] and the CUDA NMS check retained index 0.
- Ran 63 offline synthetic pytest cases successfully. These cover the shared contracts, two-frame exchange, clipping, letterbox reversal, crop validation, strict identity, accounting and deadline boundaries. No research evaluation was performed.
- With both pin files as constraints, pip found a compatible set of wheels for Ultralytics 8.4.240, Streamlit 1.68.0, pandas 3.1.2, matplotlib 3.11.2 and pycocotools 2.0.11. This was a resolver check only. Defer installation and runtime testing to the relevant phases.

### Research review still open

| Evidence inspected | Implication for EdgeVision |
| --- | --- |
| [DDS full paper, pp. 5–6 and Fig. 7](https://kuntaidu.github.io/assets/doc/DDS.pdf) uses objectness, overlap and size filters to generate feedback regions. | B2 is a simplified confidence baseline. Compare our independent motion evidence, per-frame admission and terminal ledger separately. |
| [MacEdge publisher abstract](https://doi.org/10.1016/j.future.2026.108610) describes tracking-guided offloading, recalibration and deadline-aware batching. | Full text was unavailable in this review. Verify exact admission and unresolved-region behavior from an authorized copy. |
| [AROIE](https://doi.org/10.1016/j.knosys.2026.115323) adjusts regional quantization from content features. [EVA-GARE](https://doi.org/10.1093/comjnl/bxag101) uses device-side ROI extraction and network feedback. | Distinguish encoding and subsequent adaptation from requests for retained same-frame pixels. |

Supervisor feedback is pending. Make no novelty claim until the full comparison has been reviewed.

### Original scope

1. Use the detected 64-bit Python 3.12 interpreter to create a clean local environment. Verify package compatibility before selecting versions. Revisit the briefing's Python 3.11 suggestion only if needed. Do not depend on the Windows launcher.
2. Install only the isolated dependencies needed for contracts first. Use FastAPI, Uvicorn, python-multipart, requests, NumPy, one OpenCV package and pytest. Add the inference, evaluation and UI packages in their respective phases. Record tested versions, run pip check and reproduce setup from pins.
3. Define schemas, geometry, fake clock and byte counter. Make a synthetic two-frame fixture with visibly different pixels. Use a deterministic detector double.
4. Fix ID scope, time units, status vocabulary and application byte definition in [ARCHITECTURE.md](ARCHITECTURE.md). Keep unknown thresholds, caps and costs configurable.
5. In parallel with engineering, compare the full texts of DDS and MacEdge against proposal generation, scheduling and unresolved outputs. Check AROIE and EVA-GARE for encoding and feedback distinctions. Record evidence and supervisor feedback before any novelty claim.

**Acceptance** — An offline test run round-trips multipart metadata and JPEG bytes, rejects malformed shapes and IDs, and reproduces known normalized, clipped and letterboxed coordinates. Byte counts agree with serialized synthetic messages. The core tests require neither GPU nor weights.

## Phase 2 · January 2027 · Exact-frame proof of concept

**Implemented early on 16 December 2026.** Verified scripted HTTP first and then GPU B0, B1 and B2 over independent loopback processes. The camera retained exact originals and the server requested, mapped and fused a real crop. Verified 83 deterministic tests and one opt-in detector test. See the [journal](DEVELOPMENT_JOURNAL.md). The demonstration supports review of the TRL 3 target. No formal TRL decision or detection improvement is claimed.

Before experiments, address partial-object duplicates using validation imagery, assess deadline behavior under contention and disclose any changed baseline. Keep the current demonstration intact. Obtain academic review and approval before merging.

- Build camera replay, bounded FIFO/TTL cache, preview encoder and the three FastAPI routes. Begin with a scripted ROI. Exercise the loop over real localhost HTTP in two processes.
- Review weight and software licenses. Choose one small or nano pretrained YOLO variant, record the local file hash and disable automatic downloads. Validate a matched PyTorch/torchvision build on CPU or CUDA. Record device, warm-up and peak GPU memory. Use one inference worker.
- Implement B0, B1 and B2. Preserve low-score proposals and map crop detections into original coordinates. Add simple class-wise fusion and terminal states before introducing motion.

**Tests** — Check same IDs across cameras, conflicting reuse, duplicate crop upload, eviction, missing original, stale timestamp, exact cap, one byte over cap, invalid rectangle, corrupt JPEG and late inference. Compare returned crop content with the expected source encoding. Confirm a newer frame is never substituted.

**Acceptance** — Demonstrate a repeatable preview → request → crop → final result using the frozen model and separate processes. Show the original frame ID, request, timing and ledger. A synthetic detector test alone cannot establish the TRL 3 target.

## Phase 3 · Engineering review · 16 December 2026

Implemented 3A–3I on phase-3. See [the journal](DEVELOPMENT_JOURNAL.md) for test evidence, recorded exceptions and limitations. All seven configurations run locally. Real-video trials are smoke tests only. Independent assessment of partial-object errors, scheduling estimates and historical benefit remains open. Approval is required before uploading this branch.

### Original February planning targets

- Prototype inspection map layers from live ledger geometry. Test overlapping outcomes, missing evidence and distinct communication and processing failures. Review ZoomPatch alongside DDS and MacEdge before claiming any distinction.
- Then evaluate deferred recovery independently behind an opt-in setting. Test queue saturation, duplicate keys, independent byte and time caps, frame eviction and historical versioning. Under contention verify live priority and identical frozen live snapshots before and after deferred updates. Keep live and historical recall and costs separate.

- Add thumbnail differences, grid encoding, unmatched-motion proposals, overlap merging, greedy scheduling, deadline closure and complete ledger logging.
- Add a shared paced uplink and injected round-trip delay. Start at 2 fps. Bound queues and record missed admissions when deadlines overlap. Build a Streamlit viewer from recorded events.

**Tests** — Use identical frames, a moving patch with no detector output, overlap with an accepted detection, an uncertain overlapping box, sequence resets, shake, global lighting changes and stationary misses. Test zero bandwidth, exhausted preview budget, cumulative reservations, tied priorities, delayed responses, duplicate callbacks and deadline races. Exercise same-class suppression and cross-class overlap.

**Acceptance** — Each distinct proposal closes once. Inconclusive and unserved regions remain visible. Late data cannot alter a snapshot. Reconcile observed body lengths against caps and ledger events. Check measured pacing and delay against predeclared tolerances on synthetic transfers. Display actual requests, returned regions and costs locally.

## Phase 4 · March 2027 · Paired experiments

**Executed early on 16 December 2026.** Completed the audit and delivery correction, measured pacing, selected MOT17 training sources, froze sequence-disjoint data and two-bundle calibration, and tested the evaluator. The 28-transaction pilot preceded the held matrix. The accepted settings and [protocol](EXPERIMENT_PROTOCOL.md) were committed in c756068. All 112 held method blocks ran. A separate workload measured map toggling, retention, historical revisions and live priority. The [results](RESULTS_SUMMARY.md) include negative findings. The [reproduction guide](REPRODUCIBILITY.md) covers the 15 plot pairs and evidence tables. No dataset, environment, run or model is versioned. No new dependency was needed.

**Review gate.** The study is descriptive and limited to public pedestrian annotations. Full-text gaps and broader novelty assessment remain open. Obtain approval before uploading phase-4 or starting Phase 5. The original planning targets follow.

Before evaluation, validate the emulator's measured sleep error, stratify cold starts, measure processing estimates on validation frames and fix the trace and repetition plan. Include paired mapping on/off and history on/off comparisons with live priority. Report union of inspected candidate areas separately from the candidate count. Compare historical revision delay and additional bytes separately. Never substitute historical predictions for a missed live deadline.

Check VisDrone video access and usage terms before acquiring a small authorized subset. Target 3–5 short fixed or stabilized sequences and 300–1,000 labeled sampled frames if feasible. Check camera movement and class coverage first. Split by sequence before calibration. Keep chronological neighbors for motion. Still images may support confidence-only checks.

Map person/pedestrian, bicycle, car, bus and truck explicitly against the chosen labels. Document ignored categories, difficult regions, size bins and unsupported labels. Keep annotations outside inference. Freeze preview size and quality, crop quality, detector parameters, motion thresholds, merge rules, byte budgets, scheduler weights and cost estimates on validation data.

| ID | Policy | Comparison |
| --- | --- | --- |
| B0 | High-quality full JPEG, one pass | Uncapped reference cost and detection baseline |
| B1 | Preview only | Compression effect |
| B2 | Uncertain boxes only | Simplified DDS-inspired recovery |
| P | Uncertain boxes plus unmatched motion | Primary paired comparison with B2 |
| A1 | Motion only | Isolate motion contribution |
| A2 | Dual trigger with FIFO | Compare priority at equal caps and deadlines |
| A3 | Dual trigger without budget selection | Keep safety ceiling and deadline, count late bytes separately |

Start with one validation profile, then expand across 0.5, 1, 2 and 5 Mbps uplink, RTT 20, 80 and 150 ms, and deadlines 300, 600 and 1,000 ms as feasible. Use identical replay schedules and traces. Charge motion bytes only when sent. Compare P with B2 at equal total budget, including metadata. Report offered and actual traffic. Keep B0 and A3 exceptions explicit.

**Tests** — Hand-check synthetic annotations with duplicate predictions, wrong classes, empty sets, a preview miss recovered, a lost hit and a deadline failure. Verify split disjointness, matching, AP inputs, zero denominators, timestamps, failed requests and bidirectional byte totals.

**Acceptance** — Each run has a reproducible manifest, event log and per-frame results. Recompute the architecture metrics from saved logs. Report excluded profiles, stationary misses, false triggers, bandwidth break-even and deadline failures even when recovery performs poorly.

## Phase 5 · April–May 2027 · Validation and viva

**Completed locally under revised scope.** Protected Phase 4 evidence and diagnosed scheduler choices on validation sources. Added a bounded post-live retention exchange, managed full-frame comparison, queue cleanup, a guided console and tests. Locked the design before using a new training source. Ran 288 trial transactions on MOT17-13, two repetitions on identical frames. Preserved missed deadlines and historical costs. Added [faculty findings](FINAL_RESULTS.md), [demo](FACULTY_DEMO.md), [technical guide](VIVA_TECHNICAL_GUIDE.md) and [evidence](PROJECT_EVIDENCE.md).

The current request supersedes the original manuscript and clean-environment tasks below. All checks used the existing isolated interpreter. No formal originals or manuscript were changed. Next gates are supervisor review, separate authorization to publish phase-5 and explicit instructions for academic updates.

### Original planning targets

Repeat paired runs and report variability by sequence and run. Avoid treating neighboring frames as independent trials. Audit test isolation and trace every table to measured artifacts. Reproduce a run from a fresh local environment. Prepare the IEEE-format draft, limitations, demo and viva notes. Confirm template and dates before submission.

**Acceptance** — Demonstrate the complete protocol on an authorized clip, explain at least one unresolved case and regenerate a measured plot from logs. Claim controlled validation only with supporting evidence. Keep publication and TRL 4 as targets until confirmed.

## Decisions to review before experiments

| Source of ambiguity | Working decision |
| --- | --- |
| Review slides mention a two-laptop demonstration. The briefing makes the second laptop optional. | Use two local processes and real loopback HTTP with application-layer emulation. |
| Some summaries say no overlap. The detailed algorithm uses low overlap with accepted boxes. | Calibrate accepted-box coverage and include zero coverage in validation. |
| Example ROI caps and TTLs appear alongside total frame limits. | Treat examples as illustrative. Deduct all control and preview bodies before allocating JPEG caps. Never reset the frame deadline. |
| The briefing leaves weights, byte budgets and thresholds open. | Select on validation data, record choices and freeze before held-out runs. |
| Handbook examples and published results contain numeric savings. | Keep them out of project results. Only local measured runs can support EdgeVision claims. |

The private briefing assigns protocol, camera and evaluation responsibilities. All three team members review evidence and rehearse the full transaction.
