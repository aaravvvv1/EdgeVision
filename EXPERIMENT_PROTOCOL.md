# Phase 4 prospective protocol

## Before the pilot

Freeze the SHA-256 of data/splits/mot.json at 30d0b522c87468683658a3d363bc887e81fe3ddfb53e20435ad6d1b7b20d7f69. Only train FRCNN. Validate on 02 and 10. Reserve 04, 05, 09 and 11 for held-out work. Each sequence contributes four quarter-start blocks of 15 consecutive frames after one context-only frame. No outcomes used to select windows. Evaluate COCO person against marked pedestrians. Use independent annotation matching and no boxes on failure or late receipt. Keep all source frames, including blocked sends, in denominators.

Real loopback POST with inline predictions in evaluation mode. Record separately offered bodies, admitted traffic, server closure and receipt. The prior GET is diagnostic only. Do not infer bandwidth savings from a zero-byte blocked full frame. Report comparison against B1 and offered full uploads. Use one synchronized GPU worker per run. Reset namespace, motion and cache per block and method. Randomize method order with seed 407. No held-out parameter search.

Pilot on validation only with 2 Mbps up, 5 down, RTT 80 ms and deadline 600 ms. Check all seven methods. Compare two fixed P bundles on the first four measured frames in each validation block using this same profile. Select greater pooled on-time F1, then lower mean bytes, then defaults. The second tests stricter motion, less assignment to covered cells, changed padding and size range, lower confidence thresholds, different containment, lower cost coefficients and different scheduling weights/time. Inspect crop cost residuals. Do not optimize further. Freeze exact selection and reduced profile matrix after pilot.

Pacing acceptance on the scripted 12 four-message traces requires each measured direction within −1 to +15 ms of independent expectation. Use repeated GPU observations and a bounded continuous run for reliability. Do not pool scripted outcomes with research results.

## Locked after validation and before held-out collection

Pilot 28 transactions took 11.695 s inside collection, with 22 timely deliveries. A full factorial of 60,480 transactions would take about seven hours at that pilot rate. Use one profile per chronological block, rotated by sequence index, for 1,680 transactions. Each of the four held sequences contributes 15 frames to every profile. Compare methods within frame only. Cross-profile changes confound scene, RTT, rate and deadline.

| Name | Up Mbps | Down Mbps | RTT ms | Deadline ms |
| --- | ---: | ---: | ---: | ---: |
| low | 0.5 | 5 | 150 | 300 |
| mid | 1 | 5 | 80 | 600 |
| fast | 2 | 5 | 20 | 600 |
| high | 5 | 5 | 20 | 1000 |

Use configs/frozen.json, seed 407, 60,000 live bytes except B0. Default scored 103 TP, 3 FP, 696 FN, F1 0.22762 over 32 validation frames. Alternative scored 66 TP, 4 FP, 733 FN, F1 0.15190. Retain defaults. One pass per held block. No retries of unfavorable frames. Compare matched labels at 0.5 and AP at 0.50 through 0.95 in steps of 0.05 on delivered predictions. Marked class 1 only, clipped, all visibilities, ignore unmatched nonduplicate overlaps with 2,7,8,12 or unmarked 1 at scoring IoU. Count candidate coverage by GT center. Compare genuine gains and losses to accepted initial person matches in the same transaction.

Separately replay the first 12 frames of the first block of each held sequence with P at 1 Mbps and 80 ms RTT, 600 ms live deadline. Target 2 fps, no concurrent live submissions by the same camera. Restore 5 Mbps and 20 ms RTT after the burst. Compare idle history off/on at 10 seconds after the last live admission. Retain eight originals. Probe competing polls during a separate continuous validation workload and measure the map toggle separately. No historical boxes enter live metrics.
