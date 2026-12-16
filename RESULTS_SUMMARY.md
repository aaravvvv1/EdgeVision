# Phase 4 results on this laptop

**FIFO recovered more previously missed pedestrian instances than adaptive scheduling in all four held-out sequences.** The adaptive policy spent 4.64% fewer bytes than FIFO, but made more requests for smaller crops, ran slower in paired comparisons and recovered fewer objects. All 43 P gains came from confidence-only proposals. These findings do not support an advantage for the dual trigger or the adaptive ranking on this sample.

The [protocol](EXPERIMENT_PROTOCOL.md) and [settings](configs/frozen.json) were frozen in c756068 after validation. All results below are local measurements on the [MOT17 train subset](DATASET_CARD.md). One scheduled transaction per method per held frame, 240 frames and 4,345 GT instances per method. One worker, YOLO11n CUDA, no retraining. Methods share pixels, scoring, clocks and a block profile. The graph and table folders are ignored local artifacts. [Reproduce](REPRODUCIBILITY.md) and [interpret](EVALUATION_METHODS.md) these results with the [limitations](LIMITATIONS.md).

## Live detection

| Method | TP | FP | FN | Precision | Recall | F1 | AP50 | AP50–95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 full | 414 | 8 | 3931 | .9810 | .0953 | .1737 | .0984 | .0737 |
| B1 preview | 990 | 14 | 3355 | .9861 | .2278 | .3702 | .2269 | .1649 |
| B2 confidence | 1050 | 44 | 3295 | .9598 | .2417 | .3861 | .2435 | .1671 |
| P adaptive | 1025 | 37 | 3320 | .9652 | .2359 | .3791 | .2354 | .1644 |
| A1 motion | 987 | 21 | 3358 | .9792 | .2272 | .3688 | .2259 | .1624 |
| A2 FIFO | 1090 | 55 | 3255 | .9520 | .2509 | .3971 | .2521 | .1723 |
| A3 no cost selection | 1071 | 45 | 3274 | .9597 | .2465 | .3922 | .2436 | .1699 |

Only client-timely decisions count. AP uses delivered scores at the .50 acceptance cutoff. Every method missed all 39 small GT instances. P recall was .0657 on medium and .3669 on large instances. B0 suffers mainly from failed admission. At 5 Mbps all methods delivered every decision and B0 F1 was .4691 versus P .4463 and A2 .4715.

## Communication and time

| Method | Mean bytes / offered frame | Mean ± SD client ms | Client median / p95 ms | Server median / p95 ms | Server / client timely | Timeouts / failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | 73106 | 490.7 ± 202.4 | 552.6 / 724.6 | 556.2 / 711.6 | 75 / 75 | 165 / 165 |
| B1 | 13111 | 161.4 ± 73.5 | 131.3 / 274.4 | 118.9 / 231.4 | 180 / 180 | 60 / 60 |
| B2 | 19892 | 282.0 ± 129.7 | 222.3 / 495.9 | 209.4 / 453.0 | 180 / 178 | 62 / 60 |
| P | 21066 | 370.6 ± 94.6 | 362.6 / 533.9 | 347.3 / 496.0 | 179 / 179 | 61 / 61 |
| A1 | 16033 | 244.9 ± 133.9 | 215.3 / 521.3 | 201.4 / 478.6 | 180 / 179 | 61 / 60 |
| A2 | 22092 | 344.3 ± 119.0 | 318.7 / 549.7 | 306.4 / 506.0 | 180 / 180 | 60 / 60 |
| A3 | 19843 | 284.8 ± 121.9 | 229.6 / 488.5 | 216.9 / 445.7 | 180 / 180 | 60 / 60 |

Counts use 240 scheduled frames. Client latency includes only completed deliveries, server latency only recorded closures. Their samples can differ. P timely 74.58%, timeout and failure 25.42% each. B2 had two timely server decisions that arrived late and A1 had one. P had 60 blocked uploads plus a 410 at 04 frame 264. The first crop took 82.8 ms of inference against a 40 ms estimate. The second expired. Its 633.7 ms failed attempt remains in the log.

| Profile up / RTT / deadline | P timely / 60 | P mean bytes | P median delivered ms | P gains | A2 gains |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 / 150 / 300 | 0 | 0 | undefined | 0 | 0 |
| 1 / 80 / 600 | 59 | 23590 | 464.3 | 15 | 29 |
| 2 / 20 / 600 | 60 | 30524 | 353.8 | 14 | 32 |
| 5 / 20 / 1000 | 60 | 30152 | 290.9 | 14 | 39 |

At 0.5 Mbps no method delivered a timely decision. Some B1 and B2 uploads passed the initial check but exhausted communication on return. P used 71.18% fewer actual application bytes than B0 overall, confounded by 159 blocked B0 uploads. At 5 Mbps with full delivery P used **88.78% fewer** than B0 (30,152 versus 268,721 bytes/frame) with lower F1. B0 mean offered JPEG was 275,968 bytes across profiles versus 15,202 for the preview. P sent 4,777,128 bytes up and 278,773 down, including 2,735,553 initial JPEG, 1,601,437 crop JPEG and 106,747 motion grid bytes. Diagnostic reads added 1,951,546 bytes outside live delivery. No live budget overrun. Mean handler time per scheduled frame was 87.4 ms for P, 71.8 for A2 and 28.5 for B1.

## Gains and losses

| Method | Gains / 2,278 observed misses | Recovery precision | Added bytes / gain vs B1 | Crop FP | Lost initial matches | Fusion losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 | 81 (3.56%) | 72.97% | 20093 | 30 | 21 | 1 |
| P | 43 (1.89%) | 62.32% | 44403 | 23 | 8 | 0 |
| A1 | 1 (0.04%) | 11.11% | 701386 | 7 | 4 | 0 |
| A2 | 100 (4.39%) | 70.92% | 21556 | 41 | 0 | 0 |
| A3 | 82 (3.60%) | 72.57% | 19704 | 31 | 1 | 1 |

For P, 46 crop-origin true positives and 23 false positives yielded 43 new matches. Eight initial hits became unavailable on a failed exchange. Net increase over B1 was 35 TP with 23 extra FP and 60.68% more application bytes. P cost 5.90% more than B2. A2 produced one duplicate FP, other configurations zero by the matcher. Thirteen P regions had containment rejections. Of 420 sent P JPEGs, 13 exceeded the estimate. Mean signed error −2,089 bytes and MAE 2,092 indicate generally conservative reservation.

## Inspection evidence

| Policy | Candidates | Granted | Processed | Recovered | Inconclusive | Byte / count / time skips | Expired / error | Completed | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: |
| B2 | 1707 | 180 | 179 | 103 | 76 | 1527 / 0 / 0 | 0 / 1 | 10.49% | 93.97% |
| P | 1948 | 420 | 419 | 75 | 344 | 782 / 225 / 521 | 1 / 0 | 21.51% | 96.15% |
| A1 | 250 | 129 | 129 | 11 | 118 | 75 / 3 / 43 | 0 / 0 | 51.60% | 95.60% |
| A2 | 1948 | 314 | 314 | 134 | 180 | 1198 / 48 / 388 | 0 / 0 | 16.12% | 93.12% |
| A3 | 1948 | 180 | 179 | 104 | 75 | 1768 / 0 / 0 | 0 / 1 | 9.19% | 94.66% |

B0 and B1 have no candidate denominator. P covered 1,206 of 2,278 observed misses by center (52.94%). 1,166 fell within at least one unresolved rectangle. Mean processed union was 1.35% of the image per scheduled frame. P had 1,873 unresolved candidates. Its completion ratio exceeded A2 despite lower recovery. Different candidate sets complicate comparisons. Inspection layers agreed with the ledger for all available rows. The map shows where requests were refused or inconclusive, information absent in a box-only display. It cannot localize a dropped frame or report all unproposed misses.

P requested 404 confidence-only, 13 motion-only and three joint regions. Of 250 motion-bearing proposals, 209 contained no valid pedestrian center, including 120 of 161 on moving 05. For preview misses with adjacent GT box IoU ≥ .95, 1,485 of 1,487 had no motion candidate covering the center, and 1,473 stayed missed. This is a proxy for little image displacement. Synthetic uniform light and still-frame checks showed no active motion while simulated camera shift activated cells. Real lighting effects were not isolated. See local figure 15 for a match on 04 frame 267 and an FP on frame 539.

## Scheduling and uncertainty

P minus FIFO mean across 240 pairs was −1,026 bytes (−4.64%, median −1, SD 3,134, p95 +3,568). On 179 common deliveries P took 26.86 ms longer on average (+7.82%, median +10.25, SD 65.89, p95 +141.53). P incurred 106 additional requests and processed a smaller union (1.35% versus 2.14%). A preference for inexpensive small crops is consistent with this pattern. The test cannot identify an optimal ranking.

| Source | P / FIFO gains | P / FIFO F1 |
| --- | --- | --- |
| 04 | 14 / 39 | .2415 / .2602 |
| 05 | 1 / 2 | .5681 / .5649 |
| 09 | 11 / 23 | .5039 / .5191 |
| 11 | 17 / 36 | .5911 / .6183 |

Four videos are the independent units. The frame-level spread describes the run. No significance test, confidence interval or universal ranking is warranted.

## Historical and reliability trials

Twelve scheduled live frames per held source and arm, 891 GT instances per arm. Live deadlines met on 48/48 with history off and 47/48 enabled. Median latency 488.4 vs 489.4 ms, mean 499.9 vs 501.2 ms. Live TP/FP 198/7 off and 190/7 on. Idle polling began only after live replay. The difference cannot establish causality.

The queue saw 525 potential jobs. Capacity rejected 397 immediately. All 128 grants returned terminal revisions, including 119 missing originals from 14 distinct frames. Nine inspections on two retained frames produced four protocol recoveries and five inconclusive outcomes. All three genuine historical gains and one new FP came from 11. Retrospective TP/FP went from 197/7 including late delivery to 200/8 at the ten-second horizon. The enabled live record stayed at 190/7. All version-zero checks passed. Deferred traffic was 416,675 bytes, including 191,097 poll bytes across 132 polls, about 138,892 bytes per genuine gain. Median delay to revision 6.54 s, range 4.10–8.75 s. Observed admission rates 1.71–1.99 fps. Eight-frame eviction happened before the 15 s TTL. The 32-job queue filled with early work that became stale.

A separate 72-frame, 30.64 s continuous validation replay delivered 72 timely decisions without exchange errors. Maximum client/server RSS 147,886,080 / 1,452,797,952 bytes. Peak tensors 77,056,512 bytes, sampled allocated up to 54,872,064. Seven device-wide nvidia-smi observations reported 227 MiB used of 6144. Cache peaked at 49,766,400 bytes, eight originals, 32 pending jobs and 64 retained transactions. The held server startup took 11.02 s including 5.07 s warm-up. Pacing across 4,806 real directions had median excess .393 ms, p95 .707 and maximum 9.00 ms.

Twenty-four competing probes were refused while live work was pending. Six additional unpaced validation pairs placed a live request behind historical work already in flight. Median latency 36.22 ms versus 25.60 ms without overlap. All delivered on time. The server cannot preempt a running kernel. Map toggles on 12 validation pairs measured mean client transaction times 394.7 ms enabled vs 416.5 disabled, and wall times 399.5 vs 421.2. Rendering happens after transaction timing. No speedup claim follows.
