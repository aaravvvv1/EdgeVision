# Operator manual

From PowerShell in EdgeVision run `.\Start-EdgeVision.ps1`. Wait for the ready address. The banner identifies camera state, API availability, model, GPU and tensor device. Everything runs on this laptop. Stop replay before refreshing or shutting down. Ctrl+C in the launcher stops its services. Close the browser tab separately.

## First replay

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

**Faculty demo** opens five scripted lessons. Choose a scenario and press **Run scenario** for a new exchange. The latest saved example can be shown before the button is pressed. See [the team workflow](FACULTY_DEMO.md).
