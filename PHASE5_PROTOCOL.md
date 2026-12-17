# Phase 5 prospective follow-up

Accepted reference c99c0a2. The 236-file reference inventory in runs/phase5/reference.json includes all 175 SHA-verified Phase 4 raw records and the old tables, figures, split, frozen settings, evaluation modules and six private originals. Leave the prior split and output directories untouched. Use 02 and 10 for engineering. No tuning on 04, 05, 09 or 11. The old cross-profile comparison assigned different source blocks to different profiles. Its differences may reflect scene difficulty.

## Decisions before any new sequence processing

Keep P and A2 unchanged. Compare their confidence, motion, areas, truncation, estimate errors, inference and round trips on six paired validation frames per source (IDs 2–7) at 2 Mbps up, 5 down, 20 ms RTT and 600 ms deadline. Use the original 60,000-byte experimental cap, preview JPEG 45 at 480 pixels and native JPEG 95. No new scoring model. Preserve existing proposal padding of 15% per side, clipped at image boundaries. The stored pixels must reproduce the same crop JPEG as the original. Extra surrounding scene might prevent fragments but reduces retention capacity and changes detection inputs.

## Independent check

Reserve the previously unused public MOT17-13-FRCNN training source. It has 750 frames at 25 fps and a moving bus viewpoint. Use context frames 1 and 376 followed by 12 consecutive frames each. Retrieve only 26 JPEGs, seqinfo and annotations from the same licensed official archive. No other detector copy, hidden data or test tuning. The unit of independent evidence is a single additional source, even across repeats.

Run two repetitions per window. Randomize arms within each repetition with seed 507. Match both profiles on the very same source frames. Compare live P and A2 at 1 and 5 Mbps uplink with RTT fixed at 80 ms, downlink 5 Mbps and deadline 600 ms. Compare P with historical recovery at 1 Mbps under three policies. Use the legacy historical arm for the 1 Mbps P scheduler result. Restore the link to 5 Mbps up/down and 20 ms RTT after each 12-frame burst. Target 2 fps for serial admissions and measure actual rate including post-live control. Stop at idle, budget limit, 65 attempts or 10 s after last admission. Only revisions received by this horizon count. No live backfilling. Check exact live JSON after polling.

| Arm | Eligible jobs | Pixel storage limit |
| --- | --- | --- |
| Legacy | Phase 4 priority and queue | Eight full frames |
| Managed full | Up to three instructions per frame and oldest-ID pruning | Eight full frames |
| Managed region | Same instructions and acknowledgement, independent 18 s TTL | One live frame plus up to seven frames worth of retained BGR regions, 32 regions maximum |

Use the same total 49,766,400 pixel bytes per 1080p camera. Exclude transient JPEG buffers, source input and Python object overhead from that cap. Record process RSS separately. All historical POST bodies including offers, acknowledgements, idle polls and grants share a separate 500,000-byte per-burst allowance. Health and verification GETs are outside this cost. Managed offers favor detector-order proposals before motion-only candidates with original ID for ordering. Queue order favors confidence-bearing regions then earlier expiry. No preemption of running inference. Use the existing 32-job bounded archive, exact frame identity, one active client per camera and immutable version zero.

Record the eligible pool, offers, available acknowledgements, admission, capacity losses, expirations, grants, inspections, delays, byte costs, live deadline compliance and latency. Match using Phase 4 pedestrian IoU 0.50 and ignore rules. A historical gain must be newly matched by an inspected historical source relative to that arm's delivered baseline. Historical FPs use the same source rule. Report duplicate appearances across repetitions as repeated observations. No statistical significance claims. Historical differences can reflect both admission and storage. Compare managed full and managed region for the narrower storage question.
