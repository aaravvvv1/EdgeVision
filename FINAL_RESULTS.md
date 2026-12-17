# Faculty findings • 17 December 2026

## Final interpretation at code freeze

At **5 Mbps up, 5 Mbps down, 20 ms RTT and 1,000 ms**, all methods delivered all 60 decisions. P used **88.78% fewer application bytes** than B0 (30,152 versus 268,721 per frame), with lower pedestrian F1 (.4463 versus .4691). A2 FIFO reached .4715. At 0.5 Mbps and 300 ms no method delivered a timely decision. Across profiles, failed admissions distort the byte averages. The link is emulated on one computer.

Across all profiles P reached .3791 F1 versus B1 .3702, B2 .3861 and A2 .3971. P gained 43 previously missed annotations, lost eight initial matches and added 23 crop false positives. It used 60.68% more bytes than B1. Motion alone gained one and added seven crop false positives. P's map recorded 419 inspections among 1,948 candidates, including 344 inconclusive and 75 protocol recoveries. **1,873 remained unresolved**. A surviving prediction does not establish a true match. The map does not measure the safety of uncovered space.

The Phase 5 result of **38 pooled historical gains means 19 matches in each of two repeats of the same 24 frames**. These observations can count the same person repeatedly, even within a repeat. There were 16 additional historical false positives. No statistical significance, global novelty, safety guarantee or general advantage is claimed. Phase 6 reliability checks are excluded from both studies.

**A camera can retain the exact pixels of a skipped region and answer later without changing the live decision.** On one new moving-camera video this recovered more annotated pedestrian instances than either full-frame approach. The extra communication, delay and slower capture cadence matter.

## Frozen Phase 4 reference

On 240 frames from four MOT17 training sources, FIFO recovered 100 initially missed pedestrian instances versus 43 for adaptive priority. The latter cost 4.64% fewer bytes and took 26.86 ms longer on common deliveries. All 43 gains came from confidence-only proposals. Only nine of 128 granted historical requests reached inspection, with three genuine gains. See [the unchanged reference findings](RESULTS_SUMMARY.md).

## Phase 5 validation diagnosis

Twelve paired validation frames on 02 and 10 at 2 Mbps. Adaptive and FIFO both gained six matches. Adaptive requested 44 crops against 30, with median areas 5,896 vs 9,562 px² and proposal confidence .135 vs .415. Its benefit term rewards low confidence and divides by estimated cost. Median estimates were 4,044 and 6,060 bytes versus actual medians 2,819 and 4,989. The adaptive policy favored small low-score proposals. Nineteen adaptive rectangles cut across a center-covered pedestrian compared with ten FIFO rectangles. Sixteen vs eight contained no pedestrian center. These are geometry proxies.

Neither selected a motion-bearing proposal here despite 23 available to each. Twelve adaptive calls and six FIFO calls exceeded the 40 ms inference estimate. Serial emulated waits totaled 2.572 vs 2.434 s. Adaptive saved 36,569 bytes but had 34 inconclusive inspections vs 17 and missed one live deadline. These observations support keeping FIFO as a simple option. No new scheduler was fitted.

## Independent follow-up on MOT17-13

One previously unused bus-mounted training video, 24 distinct frames, 480 annotated pedestrian instances, two repetitions. All arms used the same frames and 49,766,400-byte pixel cap. Counts below pool 48 observations per arm. Each repeat gave **0, 12 and 19 historical gains** respectively. The counts are object-frame matches and may include the same pedestrian many times.

| Metric | Original queue | Managed frames | Managed regions |
| --- | ---: | ---: | ---: |
| Eligible skipped or expired candidates | 637 | 641 | 635 |
| Explicit offers / available | — | 144 / 144 | 144 / 128 |
| Capacity rejections / submitted | 509 / 637 | 0 / 144 | 0 / 128 |
| Jobs admitted | 128 | 144 | 128 |
| Cache hits / grants | 0 / 128 | 96 / 96 | 128 / 128 |
| Inspections by horizon | 0 | 96 | 126 |
| New historical GT matches | 0 | 24 | 38 |
| New historical false positives | 0 | 12 | 16 |
| Median inspection delay from admission | undefined | 4.59 s | 7.12 s |
| Peak cached pixel bytes | 49,766,400 | 49,766,400 | 8,823,132 |
| Peak sampled camera RSS, bytes | 411,262,976 | 411,254,784 | 362,512,384 |
| Retention control bytes | 0 | 30,186 | 30,142 |
| Poll bodies, bytes | 190,202 | 144,910 | 190,560 |
| Crop exchanges, bytes | 155,719 | 793,198 | 1,077,621 |
| All historical bytes | 345,921 | 968,294 | 1,298,323 |
| Live timely / 48 | 46 | 40 | 43 |
| Live attempt median / p95 ms | 539 / 598 | 536 / 612 | 551 / 611 |
| Actual admission rate, fps | 1.80 | 1.36 | 1.35 |

The legacy queue rejected 79.9% at capacity. Managed frame eviction removed 48 jobs before polling. Region storage declined 16 offers at its 32-item limit. Two region grants had pixels but lacked sufficient remaining budget for the reserved response and stayed pending at the horizon. All 288 live decisions were checked after the bursts. Historical gains require a new match **from an inspected historical source**. A revision echo of an unavailable live output cannot earn a gain.

Compared with managed frames, regions used 82.3% less peak cached pixel storage but 34.1% more historical traffic and had 14 more gains with four additional false positives. About 175 ms of post-live control per managed frame reduced throughput. This cost is outside the original 600 ms deadline and inside the serial replay interval. No universal benefit follows.

## Same frames at different rates

Downlink 5 Mbps, RTT 80 ms, deadline 600 ms. The original queue arm provides P at 1 Mbps. The other three comparisons use live-only operation. Profiles are matched on frames. History enablement, real compute variation and resulting admission decisions remain confounders.

| Policy and uplink | Timely in runs 1 and 2, each out of 24 | Pooled live F1 | Live gains | Requests | Mean live bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| P, 1 Mbps | 22 and 24 | .1756 | 2 | 78 | 23,106 |
| P, 5 Mbps | 10 and 24 | .1479 | 9 | 144 | 28,264 |
| FIFO, 1 Mbps | 19 and 23 | .1701 | 11 | 65 | 24,809 |
| FIFO, 5 Mbps | 12 and 24 | .1720 | 24 | 118 | 32,414 |

Higher uplink allowed extra sequential work. First-pass 5 Mbps deadlines were much worse than repeat two. A rate increase alone cannot guarantee better live results. Earlier profiles used different source blocks and should not be interpreted causally either.

A separate 96-frame validation stress run delivered 93 timely decisions in 51.13 s. Two crop uploads returned HTTP 410. All 24 overlapping probes yielded to live work. Twenty-four idle polls produced 12 protocol recoveries and 12 inconclusive outcomes. Counts stayed within 64 records and 32 jobs. This does not prove sustained deployment reliability or preemption. See [evidence](PROJECT_EVIDENCE.md) and [limits](LIMITATIONS.md).
