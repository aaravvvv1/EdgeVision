# EdgeVision architecture

## Faculty presentation layer · 19 December 2026

The presentation branch starts at 5a2cfbc and keeps the existing camera, server, scheduler, retention, detector, protocol and studies intact. Home hosts a ten-stop presentation without a new service. dashboard/tour.py stores the four measured samples and controlled records in session state. Previous and Next reuse the same comparison and the same case D. Leaving clears presentation state. The standard upload pages continue to own their separate records.

dashboard/teaching.py supplies the photo analogy and source guide. dashboard/walkthrough.py converts measured image and video data into stages and timelines. The image comparison requires matching source digest, detector digest, policy and encoding plus timely delivery before a percentage can be shown. dashboard/lessons.py reads the existing synthetic cases or invokes the original local fixture. Archived photographs cannot answer crop requests.

dashboard/conversation.py narrates the confirmed messages from dashboard/protocol.py. A camera request or server reply determines the direction. A missing status produces a stationary warning. Polling supplies the later link conditions. Diagnostic reads and polls without frame grants remain available separately under Technical Mode. Traffic is measured in application bodies. Motion on screen has illustrative timing.

## Final application boundary · 18 December 2026

The application layer on final-ui extends the Phase 6 implementation. The six primary pages replace the old top-level replay selector. Existing saved replay controls remain under Video Analysis. The frozen methods, endpoint contracts, experiment configurations and truth matching stay unchanged. The UI uses the camera Client with decision delivery and local tracing enabled. There is no second inference pipeline.

| Module under src/edgevision/dashboard | Responsibility |
| --- | --- |
| app, shell, theme.css, request.svg | Navigation and health snapshot on page runs. The Home drawing is illustrative. |
| media, images, analysis | Validate and orient still pixels, camera capture, serial comparisons, measured fields, annotations and exports. |
| settings, videos, video_worker | Typed options, admission snapshots, worker lifecycle, sampling, local decode and MJPEG export. |
| results, inspection | Read completed samples, explain proposals and revisions and select a single rectangle. Coordinate scaling uses native dimensions even on reduced review frames. |
| protocol, network | Reconstruct recorded directions and statuses, present typed message metadata, count and export confirmed bytes. |
| scenarios, research | Separate scripted HTTP transactions and read-only verification of frozen studies. |
| review, session | Earlier saved replay lab, distinct from in-memory upload analysis. |

### Data lifetime

Uploads are read as bytes. File names never choose a filesystem destination. The image workflow holds the current decoded still and the latest run or four-way comparison in the browser session's server-side state. Each comparison record shares one display original and stores a decoded-pixel SHA-256. A fresh camera client prevents temporal leakage between analyses. The video worker owns one decoder and one serial camera. It snapshots immutable settings at each sampled admission and publishes only completed samples. The page polls progress while active. Playback of network messages sends no new camera requests.

The worker checks container signatures, dimensions, frame count, rates and duration. Video decoding uses a unique temporary directory below runs/final-ui/tmp. It releases handles before removing files. Encoding also uses temporary storage. User paths are never removed. A force-kill can leave a temporary folder. A refresh loses UI state and the old worker can complete within its limits. Use one trusted local session. Limits are per session. The controls provide up to 120 samples, a 96 MiB review-media stop threshold checked after each sample, up to 64 poll records, a two-minute unattended pause timeout and a target maximum of two admissions per second. These are distinct from raw pixel cache limits and total process RSS.

The review view may keep reduced originals, JPEGs and annotations after active cache eviction. These are never used to answer requests. Stored regions are keyed by camera, frame, admission and region. The live result stays immutable. Polling is manual while idle and uses the separate history allowance. Switching storage takes a new run. Exports and recorded scripted lessons persist locally and need disk space. Review thumbnails, history and exports are outside the experimental memory metric.

### Communication accounting

The optional trace stores typed JSON and measurements at the HTTP boundary. Local health and diagnostic reads are separate from the live and historical POST ledgers. For each exchange count confirmed request body and response body once. JPEG plus serialized metadata plus multipart framing equals the offered upload. A missing status cannot confirm transfer. A server rejection can still cost bytes. A response carrying a decision includes that decision in the response length. An idle poll without an assigned frame stays in the session totals. Historical messages join a frame only when its entire camera, frame and admission key matches.

The event view is completed-transaction playback with a manual refresh. Timings use the camera monotonic clock relative to admission. Local HTTP duration includes processing. The emulator adds serialization and propagation waits. An offered body and a blocked upload do not establish successful transfer. See the [operator manual](USER_MANUAL.md) for the optional loopback inspection procedure.

The 0.5/1/2/5 Mbps presets with RTT 150/80/20/20 ms are demonstration choices. Each uses 5 Mbps down. The default live deadline is 1,000 ms, live allowance 600,000 B and history allowance 500,000 B. These settings do not replace the study configurations.

## v1.0.0 runtime boundary

The [release checklist](RELEASE_CHECKLIST.md) freezes the fourteen capabilities through Phase 5. The defaults remain 127.0.0.1 on 8000 and 8501. The launcher resolves the repository root from its own path and passes a process-local EDGEVISION_PORT to the dashboard for an optional alternative API port. It checks for a Python 3.12 project environment, files and distinct free ports before spawning processes. The existing detector verifies the weight digest, CUDA tensors and warm-up. The supervisor checks the returned worker PID against its own process tree and waits for Streamlit health before browser opening. Ctrl+C allows child shutdown before a bounded fallback on owned processes.

The camera checks the diagnostic result's camera, frame and admission before confirming delivery. Control bodies have a 10-second read timeout. Historical inference timeouts close as expired with their own reason. Other processing errors stay errors. Neither can reopen the live result. The dashboard's current camera alone owns polling. Summaries appear after the frame images have been written. The UI keeps 100 paths per active session, 64 recent polls and a 160-record saved picker. Raw evidence on disk persists until separately archived. Guided recordings now go to runs/phase6/faculty.

Current modules supersede the early planning names below. Link pacing lives in common/network.py, scoring in evaluation and followup, and the UI in dashboard/app.py. The dashboard requests final prediction delivery. The stand-alone CLI defaults to the earlier acknowledgement mode. See [the installation guide](INSTALLATION_GUIDE.md) for local setup.

## Phase 5 • Selective retention after closure

Version zero still ends on the original deadline. All earlier methods remain available. A deferred-enabled camera opts into full or region storage on the initial request via X-Retain. The same opt-in is used on both managed arms. The legacy absence of this header preserves the Phase 4 path. As in earlier measurements, HTTP headers are outside serialized body accounting.

1. After closure the client sends POST /deferred/retain with the exact frame key and oldest surviving FIFO index. The server derives candidates from its own ledger. Each offer identifies up to three padded rectangles, ROI IDs, exact key, mode and absolute expiry. Offer order uses confidence-bearing proposals first and then original proposal index. Only skipped and expired candidates qualify. The local results GET can avoid a needless inquiry when there are no eligible candidates. It is a trusted same-host diagnostic dependency outside the protocol byte totals.
2. The camera validates identity, bounds, shape, mode and lifetime. For region storage it copies native BGR pixels into a read-only bounded store, keyed by camera, frame, admission and ROI. The camera does not keep an array view into a discarded frame. The fixed limits are 32 entries and a byte cap. Each accepted entry expires at the earlier of 18 seconds after control starts or 20 seconds after closure. Full-frame offers also respect the FIFO TTL. The camera sends POST /deferred/availability with only available IDs and their expiry. A duplicate acknowledgement cannot create another job.
3. The server records offered, refused, pending, expired and finished states separately from live results. Full-mode FIFO watermarks prune lost frames during inquiries and polls. Explicit expiry is reconciled on access. Queue admission never exceeds 32 jobs. Priority among managed jobs uses confidence-bearing candidates first and earliest expiry next, then original proposal order. Only acknowledged available regions occupy queue slots. Unselected regions remain visible in the live ledger. Local storage is freed on refused admission, received terminal revision or expiry. A lost ACK or result eviction can strand bounded storage until expiry. Each lease is exclusive, with the original two-attempt policy.
4. Idle grants use the existing poll and crop endpoints. The camera rechecks original coordinates, expiry and JPEG cap. The server checks the job key, lease and live priority before processing. A historical kernel already running can delay live arrivals. A returned revision contains a new list, leaving the prior diagnostic snapshot unchanged. No pixel fallback across identities is allowed.
5. Instructions, camera availability, server acknowledgements, polling, crops and replies are charged against a distinct session quota. Control runs synchronously after the transaction clock stops. Its elapsed time delays the next admission and must be reported. The formal comparison uses a combined eight-frame raw-pixel cap. The ordinary dashboard uses one current frame plus a separate 16 MiB ROI allowance in region mode. Examples are bounded RAM experiments with local clocks and no authentication. Keep them on loopback.

The [follow-up protocol](PHASE5_PROTOCOL.md) defines the comparisons and the [evidence index](PROJECT_EVIDENCE.md) links modules, tests, raw outputs and limitations. P and A2 remain unchanged. The application distinguishes accepted predictions, inspected candidates and independently labeled research outcomes.

## Phase 4 evaluation boundary

These decisions take precedence for experiments. The demonstration retains the Phase 3 acknowledgement contract. The evaluation client opts in with X-Deliver-Decision set to 1. On the final successful POST the server returns application/x-ndjson with the original acknowledgement and a second line of final predictions. It charges the newline and full prediction list before returning control to the event loop. Insufficient space omits that line and fails delivery. An empty array is a valid explicit decision. The bytes are charged to the whole frame. The proposal scheduler has no exact advance knowledge of this variable output size.

Upload serialization and outbound propagation precede dispatch. An infeasible send records an offered length and no actual transfer. A sent response incurs the entire downlink delay before application parsing, including when that delay exhausts the communication allowance. An on-time server closure, an actual client decision and an identical diagnostic snapshot within the scoring contract are all required. Only admission through parsed reply is timed for client delivery. The separate diagnostic read verifies identity and data equality. Camera flags server_timely and client_timely remain distinct. A legacy acknowledgement alone never proves delivery of predictions.

The evaluation package separates collection from annotation access. runner.py validates manifest hashes and issues independent block sessions, primes the preceding image, randomizes order and records resources. It reads annotation files only as opaque bytes for integrity checking. The detector receives no paths or GT. metrics.py loads labels offline. analysis.py reconstructs live measurements, per-sequence metrics and pairs. reliability.py records bursts, map toggles and overlapping polls. contention.py probes an already occupied GPU worker. history_analysis.py joins revisions to the exact admission at a fixed horizon. audit.py independently checks transfer formulas, caps and failure cases. figures.py renders the aggregate tables and selected measured examples.

One server per collection shares weights and a bounded store. A fresh client per block resets cache, temporal state and accounting. Completed records from other namespaces may remain until the 64-record limit. Deferred queues are drained or allowed to expire between independent bursts. Controls, budgets, metric denominators and exclusions are specified in [the methods](EVALUATION_METHODS.md). Link rate zero means pacing disabled in every implemented mode.

**Design status** — Phase 3 extends B0, B1 and B2 with P, A1, A2 and A3. The following Phase 3 decisions supersede the older Phase 2 defaults where they differ.

## Phase 3 implemented contracts

**Pipeline.** The Streamlit session runs a serial camera worker in its own process relative to FastAPI. The CLI uses the same Client. The server only receives multipart uploads and compact control messages. Version 0 closes using the original admission deadline. Timers close missing uploads. A one-thread executor owns CUDA and a timed-out kernel cannot publish a late prediction. The next live frame can receive 503 until the kernel exits. Timeout and queueing are measurable soft real-time limitations.

**Fusion.** In addition to class-aware descending-score IoU suppression, compare crops against accepted initial boxes. Reject a same-class crop fragment only when it touches a crop edge within 3%, has area at most 35% of the initial box and intersection over smaller area at least 0.85. Reject conflicting class changes at IoU at least 0.85 with an accepted initial detection. Otherwise retain distinct nested predictions. All raw mapped boxes remain in crops. These heuristics can suppress legitimate detections and cannot guarantee correctness.

**Evidence.** Motion.observe groups pairs by camera and variant with increasing source and admission time. A replay restart uses a new namespace. The first sample, timestamp reversal and dimension changes produce no grid. Downsample to 256 square grayscale pixels, blur with a 5 × 5 Gaussian, subtract the median intensity shift, threshold absolute change at 24 and apply 3 × 3 opening. Each of 256 cells carries a quantized occupancy in [0,255]. Log computation time and serialized grid length. Camera movement, local shadows, skipped frames and lighting changes may produce false proposals. Stationary missed objects may be invisible.

**Candidates.** Use tiles at or above 40 with at most 50% accepted-box union coverage on a 256-square raster. Eight-connected components become padded original-normalized rectangles. Filter motion areas outside 0.001–0.65 of the frame. Deduplicate by IoU, retain both triggers where appropriate and assign stable IDs before ranking. B0/B1 omit recovery. B2 uses only confidence, A1 uses motion, P combines both with priority, A2 uses the same adaptive feasibility checks in FIFO order. A3 bypasses estimated cost selection and retains hard request, payload and live safety limits. The configured byte ceiling serves as its safety cap.

**Admission.** For area A in pixels use estimated JPEG E = ceil(0.55 A) + 800 bytes. For uncertain detections U = 1 − score. For motion M is mean active cell strength divided by 255. Missing evidence contributes zero. Rank P by (confidence_weight × U + motion_weight × M) × trigger_bonus / (E + 2048). Weights default to one and bonus is 1.25 for both, otherwise one. Preserve insertion order for ties. Reserve 256 bytes for the reply envelope and 2048 bytes per request for metadata, multipart framing, grant and receipt. Adaptive modes reserve up to twice E within available bytes and crop cap, skipping if E cannot fit. Start with 40 ms processing per crop. Reserve the outstanding frame response plus cumulative crop exchanges. Estimated communication uses nominal directional rates, RTT and control sizes. The camera checks actual payloads and reports overruns. No trained scheduler or learned cost model.

**Emulation.** The common Link sleeps around each local POST. Each direction consumes 8 × serialized body bytes / (1000 × Mbps) milliseconds and half of one seeded jitter-adjusted RTT. Zero rate disables that direction's pacing. Link.change_at schedules changes by elapsed seconds. The dashboard applies settings to subsequent frames and polls. The policy in each frame records its profile. The scheduler cannot anticipate later changes. This is serialized application pacing with no packet-loss or congestion simulation. JSON logs separate nominal propagation and transfer, actual wait, localhost HTTP, handler and detector durations. A separate communication allowance limits synthetic waits. The processing allowance applies to aggregate detection times. The immutable live deadline also includes real processing, encoding and wait time. Server finalization and client receipt times may differ.

**Inspection.** Server regions include source and admission timestamps, coordinates, provenance, uncertainty, motion, ranking score, estimated costs, grant or refusal, crop exchange bytes, proposal and closure time. Shared frame/reply bytes are reported once at frame level. The camera overlays draw accepted initial boxes, outstanding or terminal regions and unassessed background. Labels may be suppressed when crowded. JSON preserves overlaps. Explicit errors use processing_error or communication_error layers when evidence supports attribution. Absent responses cannot establish unseen server outcomes. Let N be all post-deduplication proposals including skipped regions. Inspected = recovered + inconclusive. Unresolved = N − recovered. Skips count their individual reasons, including the request limit under budget. Completion = inspected/N, undefined when N is zero. An inconclusive region is both inspected and unresolved. This is no measure of ground-truth recall.

**Historical recovery.** Archive stores at most 32 jobs across cameras, one per exact frame and region. Eligible terminal states are budget_skipped, deadline_skipped and expired when enabled. Order by priority. Jobs expire after 20 seconds with two 3-second lease attempts. The cache retains up to eight originals, 128 MiB and normally 15 seconds, so the image can disappear sooner. Expiration is reconciled on polling or access. The camera polls POST /deferred/poll only when idle. POST /deferred/crops validates the grant and original identity. A missing original produces an explicit expiry. GET /history/{camera_id}/{frame_id} returns pending IDs and append-only revisions until record eviction. Poll and crop bodies use an independent client session budget of 500,000 bytes with conservative response reservations. Transactions remain local and volatile. Only one idle grant is served at a time by the client. The server refuses work while live frames or inference are pending. It cannot preempt a historical kernel already running. Historical outputs never replace the live snapshot. Streamlit polls manually after stop/completion and the CLI drains after replay.

## Phase 2 reference

 Sections 1–8 of the Technical Project Briefing in the private docs directory govern this design. The working decisions below take precedence over tentative later-phase design details.

## One frame across two processes

```text
Camera on Windows                         FastAPI on 127.0.0.1
admit frame, cache original BGR
make preview and motion grid
             POST /frames  -------------> validate, detect, map boxes
                                          combine candidates, reserve bytes/time
             ROI list      <------------- return JSON in the same response
look up exact original
             POST /crops   -------------> validate, re-detect, map and fuse
             receipt       <------------- record region outcome
                                          finalize on completion or deadline
             GET /results/{camera_id}/{frame_id}  (optional inspection)
```

Start with one camera, one server worker and a single loaded model, batch size one. Use bounded input queues and one serialized inference worker so deadline handling can proceed during inference. Keep frame state in memory with per-frame synchronization. Streamlit reads completed local logs outside the timed loop. No database, remote API or second computer is needed.

## Phase 2 runtime decisions

1. The camera reads only explicit local files or a synthetic fixture. It uses a run-scoped sequence across variants and stores an immutable BGR copy before encoding. Default limits are eight frames, 128 MiB of retained pixels and a 15 s TTL extended at startup for longer configured deadlines. The cache checks expiry on access and insertion. Retrieval checks admission time and both IDs. One client processes frames sequentially.
2. B0 sends a native-size quality-95 JPEG without a frame byte cap. B1 and B2 send a quality-45 preview with longest side capped at 480. The same sensor image can be verified by the SHA-256 of decoded source pixels in the summary. The detector input setting is 640 for every variant, including B0. B0 describes transmitted image size.
3. One Uvicorn process binds 127.0.0.1 with concurrency limit eight. A lock serializes submissions. A worker thread runs inference while deadline timers remain on the event loop. The body read timeout is ten seconds. Keep at most 64 transactions in insertion order and evict completed records first. Return 503 when full with all pending. Duplicate checks last for this retention window. There is no authentication. Run only on a trusted local laptop.
4. The GPU adapter warms up once, synchronizes inference, checks the returned tensor device and records peak allocated tensor memory since warm-up. It returns up to 100 boxes. The scripted adapter is for synthetic checks only. Both use the same coordinate transforms. YOLO already restores each box to the input image.
5. In B2 select scores in [0.10, 0.50), pad each side by 15% of the matching dimension and remove overlapping proposals at IoU ≥ 0.50 in detector order. Defaults allow four requests, 100,000 JPEG bytes each and 600,000 total body bytes. Reserve 256 bytes for the response envelope and 2,048 control bytes per grant before allocating JPEG caps. Admission uses remaining time and bytes only. Later work adds transfer prediction and priority scheduling.
6. Keep scores ≥ 0.50, restore native crop offsets and run descending-score greedy same-class NMS at IoU ≥ 0.50. Ties preserve initial order. Each box retains its source. A region becomes recovered only if its crop contributes a final box. Fully suppressed or low-score crops are inconclusive. A small partial object inside a large box may survive because its IoU is low.

## Modules under src/edgevision

| Module | Input and responsibility | Output |
| --- | --- | --- |
| common/contracts.py | Validate versioned frame, ROI, receipt and result schemas | Typed messages shared by camera and server |
| common/geometry.py | Apply resize, padding, clipping, scaling and offset transforms | Original-frame boxes and valid pixel slices |
| common/accounting.py | Observe serialized messages and monotonic event times | Directional byte counts and timing spans |
| common/multipart.py | Prepare requests bodies and parse them offline, check JPEG headers and decode with Pillow | Exact serialized body, typed metadata and validated JPEG bytes |
| camera/camera.py | Replay ordered authorized frames, assign IDs, use requests with bounded timeouts | Frame and crop POSTs, client events |
| camera/frame_cache.py | Retain exact BGR arrays by identity with count, memory and FIFO/TTL limits | Original or explicit miss/expiry |
| common/live.py | Validate variant, model output provenance and configuration | LiveFrame, Box and Settings |
| camera/encoding.py | Replay, resize preview, encode JPEG, check actual encoded length | JPEG bytes and dimensions or oversize status |
| camera/visual.py | Read local images and measured events after finalization | Side-by-side PNG and crop overlays |
| camera/motion.py | Compare consecutive grayscale thumbnails per sequence | Quantized grid or absent evidence |
| server/server.py | FastAPI routes, validation, queue management and deadline timers | JSON responses and immutable final snapshots |
| server/detector.py | Run one frozen local YOLO on decoded images with fixed preprocessing | Class, score and box in input-image coordinates |
| server/candidate.py | Combine uncertain boxes and uncovered motion, deduplicate | Ordered ROI proposals with trigger provenance |
| server/scheduler.py | Apply budget and time reservations | Requests and skip reasons |
| server/fusion.py | Restore crop coordinates and suppress same-class duplicates | Final original-frame detections |
| server/ledger.py | Track proposals, receipts, late events and closure | One terminal state per distinct region |
| evaluation/network_profiles.py | Pace upload bytes and inject delay on loopback | Scheduled and observed transfer events |
| evaluation/evaluate.py | Join logs and held-out labels by sequence and frame | Per-frame CSV, aggregate metrics and plots |
| dashboard/dashboard.py | Read run artifacts and authorized local replay | Streamlit preview, motion, requests, crops, results and costs |

Phase 2 keeps confidence proposals in fusion.py and simple admission in ledger.py. Separate candidate, motion, scheduling, evaluation and dashboard modules are planned. The evaluator alone will read ground truth. The server never reads a cached original or the source video directly, even on localhost.

## HTTP contract v1

### Phase 1 decisions

- Each camera process owns one FrameSequence per run-scoped camera ID. It increments from zero across clips. Use a fresh namespace on restart. Each exchange echoes camera_id, frame_id and admitted_ns. A mismatch invalidates the exchange even when frame numbers coincide. Store source_timestamp_ms separately.
- JSON arrays carry sizes, ordered rectangles and the optional 16 × 16 unsigned motion grid. Python models use tuples. The envelope carries version `v1`. Reject extra fields, numeric strings, nonfinite values and invalid dimensions. A side is limited to 8192 pixels, identifiers to 64 ASCII characters, metadata to 16 KiB and JPEG payloads to 32 MiB. These are defensive protocol limits, independent of benchmark settings.
- Only the actual JPEG counts toward max_bytes. Use validate_crop_upload against the stored request before accepting pixels. Encode the multipart body once and charge its complete length. Budget reservations are prospective. Release the relevant reservation when recording each actual attempt, even if an unexpected overrun makes remaining bytes negative.
- Use integer monotonic nanoseconds within one machine and whole remaining milliseconds on the wire. Truncate fractional TTLs. No new work starts at expiry. A final snapshot committed exactly at the deadline still counts as on time. The configured run supplies the original duration and byte limit.
- Reasons are `low_confidence`, `motion_without_detection` or `both`. A receipt describes upload handling. The final ledger describes recovery. Live duplicate tracking, concurrency and inference belong to later phases.

Use HTTP on loopback. POST bodies are multipart with a UTF-8 JSON field `metadata` and binary JPEG field `image` when pixels are available. Responses are JSON. Validate bounded dimensions, file size, decoded shape, finite coordinates, allowed statuses and ID lengths. Reject bad input before inference.

Use a run-scoped `camera_id` and increasing integer `frame_id` that never resets within that namespace. Store the source sequence, source timestamp and frame index in the replay manifest. Check admission timestamp against the original record to detect collisions. An ROI ID is unique within one frame.

### POST /frames

Send protocol version, camera_id, frame_id, source timestamp, admitted_ns, original and preview sizes as [width,height], remaining ttl_ms, and optional motion_grid. The configured run supplies variant, deadline D and per-frame budget B. For B0 the image is the full JPEG and its dimensions replace the preview dimensions.

Return camera_id, frame_id and an ordered requests array, empty when recovery is unnecessary or infeasible. Each request carries the original-normalized rectangle, reason, maximum JPEG payload and remaining TTL. An illustrative entry adapted from briefing §3 follows.

```json
{"frame_id":101,"roi_id":"r2","bbox_norm":[0.42,0.25,0.58,0.65],"reason":"motion_without_detection","max_bytes":40000,"ttl_ms":250}
```

Phase 2 requires the variant field. Identical and conflicting retained frame replays both return 409 without scheduling duplicate inference. Inspect the original via GET. Clients disable retries. GET /health returns the detector, settings and cumulative POST body counters including rejected traffic consumed by the application.

### POST /crops

Send camera_id, frame_id, roi_id, original integer rectangle, encoded dimensions and status. For `ok` include the JPEG. For `missing`, `expired` or `oversized` send metadata alone when time and reserved bytes permit. Use the exact source rectangle at native resolution and fixed high JPEG quality. Do not silently reduce quality or substitute a different frame.

Check identity, expected bounds, byte cap and expiry. Acknowledge accepted or duplicate with 200, unknown identity with 404, expired with 410, oversized with 413, invalid content with 422 and conflicting duplicates with 409. An accepted upload only confirms receipt. Apply inference at most once. Late traffic still counts toward cost.

### GET /results/{camera_id}/{frame_id}

Return 202 while pending, 200 with the final snapshot or 404 for unknown/evicted state. Include boxes, classes, scores, ROI reasons and states, timing spans, application bytes through closure and deadline outcome. Bound result retention separately from the camera cache. Keep later traffic in the event log without mutating the decision.

### Reading the measurements

Every live process uses perf_counter_ns on this Windows host. Never compare these absolute timestamps across laptops. A future remote protocol must propagate remaining durations, account for transit and record client round trips and server-local intervals separately.

- Client events store JPEG and metadata sizes inside the complete multipart body. Count up and down once per POST. GET result inspection is separate in with_inspection. Health checks, HTTP transport headers, TCP/IP overhead and disk output are excluded. A failed exchange without a response retains attempted bytes and sets bytes_complete false. Per-frame server totals describe admitted messages through closure. Global POST counters also include consumed invalid and duplicate messages.
- HTTP duration includes client preparation inside requests, local transport and server processing. The server records arrival from the client dispatch stamp and reports handler time in X-Server-Ns. The residual includes client and framework overhead. It cannot isolate network propagation. The GET snapshot includes initial and crop detection spans, fusion, original key, deadline, finalization time, mapped boxes and revision 0. Admission to last POST response is transaction_ns. Admission to server closure is finalized_ns minus admitted_ns.
- Timers close unserved requests as expired. Actual finalization can run late and is recorded without backdating. Timeouts cannot interrupt an in-flight GPU kernel. Late predictions are discarded. No WAN transfer estimate or traffic emulation is active.

## Coordinates and proposals

1. Use half-open original pixel rectangles [x1,y1,x2,y2). Reverse detector padding and scale exactly once, respecting any automatic conversion by the detector adapter. Scale preview coordinates to the original using actual width and height ratios. Divide by original dimensions for normalized requests. Clamp to [0,1], floor left/top, ceil right/bottom, clip and reject empty boxes. On return, undo crop resizing and add its original top-left offset.
2. Keep detector outputs down to a validation-selected candidate threshold c. Accept scores at or above a separate threshold a, with c < a. Expand boxes in [c,a) by a calibrated margin for trigger A.
3. For trigger B, threshold absolute grayscale differences and quantize changed-pixel fractions into a row-major 16 × 16 grid of integers 0–255. Omit evidence on the first frame, sequence changes or discontinuities. Start with fixed or stabilized views. Log shake and lighting failures.
4. The overview says no overlap, while briefing §2 allows low overlap with accepted detections. Use the fraction of each active tile covered by the union of accepted boxes, with a validation-selected maximum. Zero allows only uncovered tiles. Merge neighboring eligible tiles, then merge redundant proposals by a fixed overlap rule. Preserve both reasons on merged regions. Assign IDs after deduplication.
5. Combine accepted preview boxes with qualifying crop detections and apply class-wise non-maximum suppression in original coordinates. Keep pre-acceptance scores separately for AP evaluation. A motion-only region can be proposed without any detector box. Stationary misses and confidently wrong detections may escape both triggers.

## Admission and accounting

Use one monotonic clock shared across processes on this Windows host. Test clock comparability. Start at replay admission before encoding. Compute absolute expiry as admission + D. A returned TTL can shorten the local allowance but never restart the clock. Finalize when all work terminates or at expiry. Check the clock again before committing inference. Log delayed finalization using actual time, without backdating.

- Define application bytes as serialized HTTP message bodies in both directions, including JSON, JPEG, multipart boundaries and part headers. Log HTTP transport headers and wire measurements separately if collected. Count every actual attempt, error body and receipt once. Benchmark runs read local results and do no polling. Count any inspection GET traffic separately and disclose it.
- For capped runs, charge the preview and metadata first. Reserve the bounded frame response, crop metadata, JPEG caps and acknowledgements, including possible failure messages. Serialize to check reservations before sending. Skip a frame that cannot fit even the initial exchange and log it in the replay denominator. Do not silently exclude overruns or failed transfers.
- Estimate crop bytes from area and validation bytes per pixel plus overhead. Rank by priority divided by estimated bytes, with stable proposal order for ties. Known classes may use class weight and uncertainty. Unknown classes use motion and location only. Reserve the granted maximum, not just the average estimate.
- At positive uplink R bits/s estimate upload time as 8 × bytes / R seconds. Include remaining feedback delay, encoding, queueing, upload, inference, fusion and earlier reservations. Admit only if cumulative cost fits both remaining time and bytes. Zero bandwidth blocks upload. Record which constraint failed.
- Validate payload length at the camera and server. A cap equality passes. Oversized payloads stay local. Hard limits apply to planned transmissions. Flag and reconcile any unexpected excess traffic in the run log.

## Region outcomes

A distinct proposal becomes skipped or requested. A requested region may be received and processed. Close each proposal exactly once.

| Terminal outcome | Interpretation |
| --- | --- |
| recovered | A qualifying crop detection survives fusion for this region before expiry |
| inconclusive | No qualifying crop detection survives |
| budget_skipped / deadline_skipped | Admission denied |
| expired | No timely completion, including a stale cache entry |
| error | Missing original, oversize, invalid data or processing failure, with detail |

All outcomes except recovered remain unresolved. A recovered region is a protocol outcome. Only independent label matching can establish a recovered missed object. Log duplicates and late arrivals as events without reopening records.

## Evaluation contract

Use identical sampled frames, frozen weights, preprocessing settings, class map and network traces across paired runs. Record every admission, sent/received body size, direction, time, stage, outcome and reason. Save configuration, versions, device, weight hash, sequence manifest, seeds and revision with each run. Keep raw events separate from summaries.

- Report total bytes and savings as 100 × (B0 bytes − method bytes) / B0 bytes on paired frames. Match high-quality JPEG settings between B0 and crops. Include grid overhead, request counts, retries and client processing.
- Report admission-to-server-finalization p50/p95, timely frames divided by all scheduled frames, drops and reasons. Show missing completions separately. Use no detections for unavailable results in deadline-constrained scoring.
- Match predictions to labels one-to-one within class at IoU ≥ 0.5. Report precision, recall by size/class and standard AP/mAP@0.5, extending to 0.5:0.95 if feasible. Document evaluator, ignore rules and score cutoff.
- Recovered-miss rate divides previously missed labeled objects now matched by all preview-missed labeled objects. Unresolved rate divides unresolved distinct proposals by all distinct proposals. Show counts and mark zero denominators undefined. Also report motion proposals without matched labels and preview hits lost after fusion.
- Describe measurements as local application-layer emulation. Draw no conclusions about real WAN latency, packet loss or deployment safety from loopback.

## Research extensions beyond Phase 2

**Network-aware inspection completeness mapping.** Retain candidate rectangles in original coordinates even when never granted. Combine them with accepted preview boxes, request IDs, source IDs and terminal outcomes. A later renderer will start with unassessed pixels and overlay accepted preview, further inspection required, recovered, inconclusive, budget-skipped, deadline-skipped, expired, processing error and communication error layers. Preserve overlapping layers and time of observation. Map coverage concerns candidate processing only. Neither blank areas nor detections establish safety.

**Deferred region recovery.** After live closure, eligible communication failures may enqueue one record per (camera_id, frame_id, admitted_ns, roi_id), carrying the original source timestamp, rectangle, cause, independent expiry and deferred byte allowance. Use a bounded queue with explicit rejection and expiry reasons. Recheck original availability and the exact key before sending. Give live traffic first claim on bandwidth, cache and inference. Expired or evicted originals cannot be replaced. Append successful late observations under a new historical revision linked to the immutable live version 0. Deduplicate attempts and never display a historical detection as live. These were deferred in Phase 2 and implemented in Phase 3 as described above.
