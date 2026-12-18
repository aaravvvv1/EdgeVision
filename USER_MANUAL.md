# Operator manual

## Six-page presentation workflow

Start `.\Start-EdgeVision.ps1` from the project root and wait for **Home**. Check Connected, yolo11n.pt and cuda:0. Keep one tab open. Stop the worker before reloading, then use Ctrl+C in the launcher when finished.

Choose **Start Faculty Demo** for a ten-stop introduction with optional speaker notes. Stop 4 collects four transmissions of the packaged sample once per tour. Stop 5 replays the P exchange. Step controls operate within that recording. The top Previous and Next buttons change presentation stops. Stops 7–9 use recorded scripted cases B and D, running a local fixture when no example exists. The street photo illustrates the situation. It is separate from the scripted test input. Finish or Exit demo clears tour state. Selecting another sidebar page also leaves the tour. Open **How the Backend Works** on Home for source references.

### Image Analysis

Drop a local JPG/JPEG, PNG or still WebP, browse, or press **Use sample image** for bus.jpg. Check filename, size and orientation-corrected dimensions. Use **Fast Network**, P and **Analyze Image**. Read the two rows in order. They show the original, encoded input, initial predictions, requested area, crop and final decision. The outlined patch uses original bounds. Scores on different predictions cannot be compared as a change in accuracy. Expand **Detection, region and inspection details**. In **Requested regions**, pick the candidate for reason, original bounds, estimate, granted cap, cost and outcome. View the map and legend. Diagonal stripes mean inspection was inconclusive. Purple borders indicate a queued region at acknowledgement. No earlier frame exists for motion.

**Compare Transmission Methods** repeats the same decoded pixels in B0, B1, B2 and P. Inspect each method in the selector, scroll the table horizontally for timings and deadlines, and download PNG, CSV, JSON and summary before replacing results. A deadline refusal can leave the percentage blank. Higher counts alone tell us nothing about precision. Change the file or press **Clear Image** to discard results. Limits default to 20 MiB, 20 million pixels and 8,192 per side. The local browser retains any downloads you choose.

### Video Analysis

Upload MP4, MOV or AVI up to 100 MiB and 300 s using a supported local decoder. Open **Original video · Preview footage**. After analysis, the banner summarizes link changes. The sample timeline reports capture, any confirmed deferral and separate historical outcomes. Times marked + measure elapsed time since admission. Playback in a browser depends on codec support, so use the first decoded frame to confirm contents. Try **Use sample video**, P, **Very Slow Network**, **Recover earlier unresolved regions**, and **Advanced Settings → Sample every N frames** set to 4. Leave storage at **Retain selected regions**. Press **Start Analysis**, change to **Fast Network** after the first sample and let it finish. The displayed applied settings belong to each recorded sample. Link, deadline, live budget, map and preview changes affect subsequent admissions. Method, sampling, history allowance and storage need a fresh run.

**Pause** waits between samples, **Resume** continues and **Stop** lets the in-flight operation finish. A two-minute pause stops the worker. **Replay** starts a new camera with current controls. **Reset** requests a stop and clears input and results on completion. Download before replay, reset or refresh. A refresh creates a new UI session and the old bounded worker may finish without a viewer.

After completion or stop, promptly press **Poll historical queue** on Fast Network. Each click can return one separate revision. Timing, eligibility and available pixels determine the outcome. Switching methods or checking an archived image cannot restore missing pixels. In **Review sample** select a later frame. Expand **Review detections, regions and motion → Motion evidence**. Motion shows change between sampled frames. An orange cell need not contain an object.

Use **Prepare annotated video → Download annotated video** for 960 × 576 MJPEG AVI at 2 samples/s without audio. Labels give source frame and time. Unsampled frames are omitted. **Frame CSV**, **Records JSON**, **Detection summary** and **Inspection summary** describe the completed subset. The source label counts from 1, JSON source_index from 0. A frame ID is a camera admission sequence number.

### Link controls

| Emulated preset | Up / down Mbps | RTT ms |
| --- | --- | --- |
| Very Slow | 0.5 / 5 | 150 |
| Limited | 1 / 5 | 80 |
| Normal | 2 / 5 | 20 |
| Fast | 5 / 5 | 20 |

**Custom Network** unlocks both rates and RTT. Zero disables pacing in that direction. Advanced settings include jitter, deadline (default 1,000 ms), live allowance (600,000 B), encoding and map. For video the history budget defaults to 500,000 B. Choose the scheduling policy via the recovery configuration. B0 is uncapped. All measurements use local HTTP and emulation.

### Network Communication

Choose a recording and frame. Visual Mode automatically shows the actual application conversation. Use Play, Pause, Replay, Previous Step and Next Step. Open **Technical Mode** for the message type filter, diagnostic reads, exact data and exports. **Refresh records** includes newly finished samples. **Inspect a message** selects an entry in the technical inspector independently of the visual player. The arrow shows an observed direction. A cross marks an unconfirmed exchange. Open **HTTP transaction inspector** for typed JSON. Expand statistics for timings, settings and session polls. Compare the camera and server views and open the protocol reference. Download event CSV, transaction JSON, metrics JSON, flow PNG and annotation. Keep these files private.

The frame totals include confirmed POST bodies only. Upload and download include the selected frame's live and historical exchanges. A poll with no grant belongs to the session. Diagnostic GETs are separate. Metadata, JPEG and multipart framing are parts of a body. Avoid adding them twice. HTTP duration includes handler time. Injected waits are separate.

Optional packet inspection is unnecessary for the demonstration. If Wireshark already has permitted loopback capture, restrict capture to your own local session, use display filter `tcp.port == 8000` (or the chosen API port) and inspect HTTP POST requests and replies. Stop capture immediately. Keep captures private because they may contain images. TCP segmentation, headers, acknowledgements and retransmissions affect packet sizes. Skip this step if access or drivers are unavailable.

### Project Demonstration and Research Results

Choose a situation and press **Run Demonstration** for a fresh scripted HTTP exchange. D is the principal lesson. See the [script](FACULTY_PRESENTATION_SCRIPT.md). In **Research Results** switch between Phase 4 and Phase 5, select a graph and download its original PNG. These are frozen measurements. Uploads cannot modify these tables.

From PowerShell in EdgeVision run `.\Start-EdgeVision.ps1`. Wait for the ready address. The sidebar identifies camera state, API availability, model, GPU and tensor device. Everything runs on this laptop. Stop replay before refreshing or shutting down. Ctrl+C in the launcher stops its services. Close the browser tab separately.

## Saved replay lab

The following legacy controls live under **Video Analysis → Open saved replay lab**. This optional lab saves evidence under runs. Use **Back to Video Analysis** to return.

1. Choose **Live replay**, then **Local source**. Use traffic.mp4 from data/raw or the packaged bus.jpg. A still produces one frame. **Sample every N frames** sets the video stride. At stride 15 a 30 FPS video advances half a second per sample. The camera targets two samples per second for up to 120 frames and can run slower.
2. **Recovery configuration** selects B0 full JPEG, B1 preview alone, B2 confidence only, P confidence and motion ranked by estimated benefit per byte, A1 motion only, A2 the same feasibility checks in proposal order, or A3 proposal order without estimated-cost selection. Hard limits still apply. Begin with P.
3. Set **Up** 2 Mbps, **Down** 5 Mbps, **RTT** 20 ms, **Live** 1000 ms and **Live budget** 600000 bytes. Up and Down emulate serialization. Zero disables pacing in that direction. RTT adds round-trip propagation. Live is the deadline from admission. Budget counts both POST directions except that B0 is uncapped.
4. **Encoding and jitter** sets preview longest side, JPEG quality and seeded RTT variation. Start at 480, 45 and 0 ms. B0 uses full size. Crops use quality 95. **Inspection overlay** draws spatial status and motion on saved frames.
5. **Start** and **Replay** create fresh camera identities. **Pause** takes effect between frames, **Resume** continues and **Stop** finishes the active transaction. A pause beyond two minutes stops the worker. Source, stride and storage are fixed while running. Changes to the link, method, budget or encoding apply on the next frame. Avoid changing settings during comparisons.
6. After stopping, **Recorded evidence** selects a camera and frame. **Refresh saved evidence** rescans recent summaries. A page reload starts a new UI session and cannot restore a volatile camera cache. A disconnected worker can finish its bounded replay. Check disk space periodically because saved evidence persists.

## Reading the screen

- **Live bodies** counts measured POST payloads and replies including framing. **End to end** includes encoding, emulated waits and local HTTP through the last live reply or failure. **Inspected / candidates** counts recovered plus inconclusive inspections. **Client deadline** distinguishes a confirmed decision from a late, undelivered or unverified one. A legacy receipt alone cannot confirm prediction delivery.
- **Inspection** shows the received JPEG and a camera overlay. Expand **How to read the inspection map** for text labels. Pick **Inspect a region** for its ID, original coordinates, trigger, refusal and byte count. Expand its communication history. A recovered prediction can be incorrect. An inconclusive inspection remains unresolved. An unassessed area has no safety guarantee.
- **Camera & crops** separates the local original, motion evidence, initial scores, server requests, fused server output and individual crop images. A prepared JPEG may have no confirmed transfer. Check Events. Only timely decisions count as live deliveries.
- **Link timing** separates measured up/down body bytes, historical session cost, localhost HTTP, included handler time and emulated waits. Do not add server time to HTTP time. Diagnostic GETs, headers and packet overhead are outside live POST totals.
- **History** shows saved polls and numbered revisions. Select **Historical event** to inspect the associated old frame and predictions. Version zero stays unchanged.
- **Baselines** compares matching decoded pixel hashes in the same run. A single-mode replay may show just one row. Use the all-mode command in the README to populate more rows. These observations have no accuracy labels.
- **Events** lists attempts, status codes and region details. **Export frame summary** and **Export communication log** save JSON locally. Keep all exports private.

## Historical review

Enable **Defer unresolved regions** before starting. **Historical storage** offers Retain regions (one original plus a 16 MiB region allowance), Managed full frames (confirm availability in the FIFO), or Phase 4 full frames (legacy queue). Try 1 Mbps up and 600 ms. Stop or finish, select the same camera, restore 5 Mbps and use **History → Poll historical queue** promptly. Each click seeks at most one idle job under a separate 500,000-byte session allowance. The region may expire, be refused or yield no new prediction. Use **Check current historical status** on a managed frame for its present state. Changing storage requires a fresh replay.

**Project Demonstration** opens five scripted lessons. Choose a scenario and press **Run Demonstration** for a new exchange. The latest saved example can be shown before the button is pressed. See [the team workflow](FACULTY_DEMO.md).
