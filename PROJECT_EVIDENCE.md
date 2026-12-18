# Evidence index

## Faculty usability verification · 19 December 2026

Local Chrome screenshots at laptop scale are in [runs/faculty-ui/screens](runs/faculty-ui/screens). The [checksum list](runs/faculty-ui/screens-and-cases.sha256) covers 31 captures and the five selected scripted recordings. The original checkpoint set is unchanged. New scripted runs receive unique names in the existing local lesson folder. Measurements can vary slightly with timestamps and serialized lengths.

| Walkthrough | Genuine browser captures |
| --- | --- |
| Home and teaching | [Home](runs/faculty-ui/screens/Home.png), [source guide](runs/faculty-ui/screens/Backend.png), [retention](runs/faculty-ui/screens/Tour-08.png), [historical review](runs/faculty-ui/screens/Tour-09.png), [findings](runs/faculty-ui/screens/Tour-10.png) |
| Real uploads | [Six image stages](runs/faculty-ui/screens/Image.png), [comparison](runs/faculty-ui/screens/Comparison.png), [no request](runs/faculty-ui/screens/NoCrop.png), [blocked](runs/faculty-ui/screens/Blocked.png), [video](runs/faculty-ui/screens/Video.png), [history](runs/faculty-ui/screens/History.png) |
| Conversation | [Request](runs/faculty-ui/screens/Network.png), [reply](runs/faculty-ui/screens/Reply.png), [crop](runs/faculty-ui/screens/Crop.png), [technical inspector](runs/faculty-ui/screens/Technical.png) |
| Controlled cases | [A](runs/faculty-ui/screens/A.png), [B](runs/faculty-ui/screens/B.png), [C](runs/faculty-ui/screens/C.png), [D](runs/faculty-ui/screens/D.png), [eviction timeline](runs/faculty-ui/screens/D-Timeline.png), [E](runs/faculty-ui/screens/E.png) |
| Studies | [Live](runs/faculty-ui/screens/LiveStudy.png), [historical](runs/faculty-ui/screens/HistoryStudy.png) |

The real image example transferred 40,699 live bytes. The weak skateboard prediction and the person score in the crop represent different predictions. No additional accepted object resulted. The dynamic video run delivered 14 of 16 samples on time and returned a separate historical revision. These are engineering examples without accuracy labels.

The latest A–E runs each kept the original live result unchanged. A recovered immediately. B refused on bytes. C recovered while the full frame was present. D recovered after eviction with exact pixels verified, 1,152,000 versus 486,720 stored bytes and 10,440 live versus 31,746 historical communication bytes. E expired and reported no substitute. Its 680 historical bytes include an idle poll. Confirmed POST sizes reconciled in both directions. Visual playback skips diagnostic GETs and keeps unassigned polls outside the frame total.

The deterministic suite passed 176 tests in 57.21 seconds, with one separate GPU test in 14.55 seconds. The browser journey checked all ten stops, Previous and Finish, real uploads, changed link settings, the message animation direction, playback controls, all five fresh cases and both study views. No formal faculty comprehension study was performed.

The existing input verifier checked 717 distinct paths across overlapping inventories. The 3,048 and 80 private files from the two backup layers matched their respective digests. No experiments were rerun. The existing backups correspond to final-ui and its predecessor, not this new presentation commit.

## Final application · 18 December 2026

These local links are excluded from Git. The following are functional checks with authorized sample media, separate from held-out measurements. The recording directory contains the browser exports from the full verified journey. Additional screenshots can come from repeat runs with different timing.

| Evidence | Open locally |
| --- | --- |
| Entry and image | [Home](runs/final-ui/screens/Home.png), [upload](runs/final-ui/screens/Image.png), [result](runs/final-ui/screens/ImageResult.png), [map](runs/final-ui/screens/Map.png), [four methods](runs/final-ui/screens/FourMethods.png), [comparison CSV](runs/final-ui/verified/comparison.csv), [raw records](runs/final-ui/verified/comparison.json) |
| HTTP | [Network](runs/final-ui/screens/Network.png), [inspector](runs/final-ui/screens/Inspector.png), [crop](runs/final-ui/screens/Crop.png), [messages](runs/final-ui/verified/communication.csv), [transaction](runs/final-ui/verified/transaction.json), [flow](runs/final-ui/verified/transaction.png) |
| Video | [upload](runs/final-ui/screens/Video.png), [summary](runs/final-ui/screens/VideoResult.png), [motion](runs/final-ui/screens/Motion.png), [revision](runs/final-ui/screens/Historical.png), [frame CSV](runs/final-ui/verified/frames.csv), [JSON](runs/final-ui/verified/video.json), [sampled AVI](runs/final-ui/verified/edgevision-samples.avi) |
| Scripted lessons | [cards](runs/final-ui/screens/Project.png), [A](runs/final-ui/screens/A.png), [B](runs/final-ui/screens/B.png), [C](runs/final-ui/screens/C.png), [D](runs/final-ui/screens/D.png), [storage](runs/final-ui/screens/D-retention.png), [historical POST](runs/final-ui/screens/HistoricalHTTP.png), [E](runs/final-ui/screens/E.png), [records](runs/final-ui/faculty) |
| Verified studies | [Phase 4](runs/final-ui/screens/Research.png), [Phase 5](runs/final-ui/screens/Phase5.png), [live graph](runs/final-ui/screens/Graph-Live.png), [history graph](runs/final-ui/screens/Graph-Historical.png) |
| Reliability | [Seven-mode run](runs/final-ui/workload.json), [procedure](runs/final-ui/workload.py), [acceptance and limitations](RELEASE_CHECKLIST.md) |

### Reading the recorded examples

**Image.** The packaged 137,419-byte 810 × 1080 bus.jpg ran through the HTTP camera using the frozen CUDA model. P alone took 289.28 ms, with five predictions, one inspected region and one unresolved candidate. Rectangle [644, 811, 810, 895) produced a contained same-class edge fragment. No qualifying new detection survived fusion. The temporal grid was absent.

The fresh comparison used identical decoded pixel hashes, 5 Mbps each way, 20 ms RTT and a 1,000 ms deadline. Each row was timely. All JPEG sizes refer to the transmitted encodings, which can exceed the size of the original disk file.

| Mode | JPEG B | POST B both ways | Predictions | Inspected | End to end ms | Fewer B vs B0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | 329855 | 331230 | 5 | 0 | 618.90 | reference |
| B1 | 27953 | 29341 | 5 | 0 | 116.38 | 91.14% |
| B2 | 38528 | 40697 | 5 | 1 | 185.32 | 87.71% |
| P | 38528 | 40695 | 5 | 1 | 188.35 | 87.71% |

P sent 28,687 B in /frames (27,953 JPEG, 441 metadata, 293 framing) and received 282 B. /crops sent 11,053 B (10,575 JPEG, 185 metadata, 293 framing) and received 673 B. Both returned HTTP 200. The /results read cost 3,605 B separately. In the [slower comparison](runs/final-ui/downloads/comparison.csv), B0 could not fit its upload in time at 2 Mbps. Its zero confirmed bytes give no valid savings comparison.

**Video.** The 62-frame 640 × 360 traffic.mp4 source reported 30 fps. Sixteen samples at stride 4 generated 15 motion grids. Two admissions used 0.5 Mbps up with 150 ms RTT and fourteen used 5 Mbps with 20 ms RTT. All sixteen delivered on time at 1.64 admissions/s. The 60 inspected candidates included six model recoveries. None of the inspected candidates carried a motion trigger in this run. There were 407 unresolved candidates across samples, including inconclusive inspections. The separate seven-mode run did inspect motion proposals.

The browser video used 311,201 live B and 13,974 historical B including 4,214 B for the successful idle exchange. Frame 0, r0 returned revision 1 with status recovered. Review the recorded detections separately from ground truth. OpenCV read all 16 downloaded MJPEG frames at 960 × 576 and 2 fps, then reached EOF. The two downloaded research PNGs matched their source files exactly. All 25 browser captures were decoded or checked with Pillow.

### Scripted case log

| Case | Live B | Historical B | Result |
| --- | ---: | ---: | --- |
| A | 40630 | 0 | One recovered live prediction |
| B | 10438 | 0 | Data allowance prevented grant |
| C | 10438 | 31735 | Time refusal then recovered revision 1 with original present |
| D | 10438 | 31735 | Time refusal then recovered revision 1 after full-frame eviction |
| E | 10438 | 675 | Expired revision 1, no historical crop, idle poll charged to session |

All five live snapshots matched their post-run reads. D verified the identity and exact pixel equality of the 486,720-byte retained slice from a 1,152,000-byte original before polling. The historical crop POST request body was 29,837 B. Raw storage and JPEG message cost have different units of comparison.

## Final software validation · separate from the research samples

- [Release checks](RELEASE_CHECKLIST.md), [ten-minute raw log](runs/phase6/soak-1797523837204089400.jsonl) and [summary](runs/phase6/soak-summary.json). One line per attempt. Resources are sampled after work. The generator is [validate_release.py](scripts/validate_release.py).
- [All modes, three video samples](runs/cam-711d0ccaa6134a0f878642968ffba04d), [browser frame](runs/cam-7a0bc77104974ff880f59d4e007a312a/4-P/summary.json), [replay](runs/cam-f63b756e18fc4a0cb668dec969163e8c) and [targeted history check](runs/phase6/postfix-video.json).
- [Real YOLO replay](runs/phase6/screens/Live.png), [camera and crops](runs/phase6/screens/Camera.png), [link](runs/phase6/screens/Link.png), [scripted A](runs/phase6/screens/A.png), [B](runs/phase6/screens/B.png), [C](runs/phase6/screens/C.png), [D](runs/phase6/screens/D.png), [E](runs/phase6/screens/E.png) and [two fresh records per lesson at freeze](runs/phase6/faculty).
- Run `.\.venv\Scripts\python.exe scripts\verify_evidence.py` to verify both studies in place and regenerate derived files in temporary storage. **The legacy commands below must run only in a separate reproduction workspace.** They write fixed paths. The release backup inventory covers the local evidence and the bundle. None of the local media or measurement links resolve on a code-only checkout.

The six academic originals are private. [Faculty results](FINAL_RESULTS.md), [demonstration steps](FACULTY_DEMO.md), [viva guide](VIVA_TECHNICAL_GUIDE.md) and the [prior-art review](RESEARCH_NOVELTY.md) are separate engineering notes. Local data and generated artifacts below are deliberately absent from Git.

## What can be verified

| Claim | Source and tests | Recorded local evidence |
| --- | --- | --- |
| Phase 4 remained frozen | Git c99c0a2, [original protocol](EXPERIMENT_PROTOCOL.md), [original findings](RESULTS_SUMMARY.md) | [Original inventory](runs/evidence.sha256), [236-file guard](runs/phase5/reference.json) |
| Exact retained pixels | [Store](src/edgevision/camera/retention.py), [schemas](src/edgevision/common/retention.py), [synthetic checks](tests/unit/test_retention.py) | [Guided records](runs/phase5/faculty) |
| Availability and immutable history | [Admission](src/edgevision/server/retention.py), [queue](src/edgevision/server/deferred.py), [camera exchanges](src/edgevision/camera/deferred.py), [HTTP tests](tests/integration/test_retention_http.py) | [Burst records](runs/phase5/independent), [poll cost ledger](runs/phase5/derived/polls.csv) |
| Scheduler investigation | [Original scheduler](src/edgevision/server/scheduler.py), [diagnostics](src/edgevision/followup/scheduler_review.py) | [Validation records](runs/phase5/validation), [crop measurements](runs/phase5/derived/scheduler-crops.csv), [frame measurements](runs/phase5/derived/scheduler-frames.csv) |
| Matched comparison | [Locked design](PHASE5_PROTOCOL.md), [trial collector](src/edgevision/followup/trials.py), [scoring](src/edgevision/followup/report.py) | [Manifest](data/splits/mot13.json), [snapshot](runs/phase5/independent/snapshot.json), [frames](runs/phase5/derived/frames.csv), [blocks](runs/phase5/derived/blocks.csv), [repeats](runs/phase5/derived/repeats.csv), [arms](runs/phase5/derived/arms.csv) |
| Finite workload and priority | [Supplemental replay](src/edgevision/followup/pressure.py), [120-frame synthetic test](tests/integration/test_faculty.py) | [96 GPU frames](runs/phase5/pressure-1797521842088954200.json) |
| Actual console | [Dashboard](src/edgevision/dashboard/app.py), [lessons](src/edgevision/dashboard/scenarios.py), [inspection view](src/edgevision/dashboard/inspection.py) | [Live GPU capture](runs/phase5/screens/Live.png), [last frame](runs/cam-271cfd0ce4b64f2aa3dd73523e75e0f7/4-P/summary.json) |

### Presentation assets

- Historical comparison in [PNG](runs/phase5/derived/historical.png) and [SVG](runs/phase5/derived/historical.svg).
- Matched network comparison in [PNG](runs/phase5/derived/network.png) and [SVG](runs/phase5/derived/network.svg).
- Guided browser captures for [A · preview and crop](runs/phase5/screens/A.png), [B · refusal](runs/phase5/screens/B.png), [C · restoration](runs/phase5/screens/C.png), [D · eviction](runs/phase5/screens/D.png) and [E · expiry](runs/phase5/screens/E.png). Synthetic demonstrations use real HTTP with scripted detections. The live screenshot uses the local YOLO11n model and an unannotated illustration.
- Original [Phase 4 graphs](runs/figures) and [tables](runs/tables) remain separate. The [Phase 5 output inventory](runs/phase5/evidence.sha256) lists the evidence present at handoff.

## Reproduction on Windows

The existing .venv, local weights, original validation subset, and the new manifest are required. Use the project root. Use a separate copy with local measurements for these commands. They rebuild the Phase 5 summaries and plots at their original relative paths.

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py -c "from edgevision.followup.trials import check_reference; check_reference()"
& $py -m edgevision.followup.scheduler_review
& $py -m edgevision.followup.report
& $py -m pytest -q
& $py -m pytest -q tests/gpu_yolo.py
& $py -m pip check
```

For a fresh reproduction use a separate local checkout with its own ignored assets. Consult [the Phase 4 setup](REPRODUCIBILITY.md) for the original data and checkpoint. Keep existing copies of recorded results untouched. The independent manifest was acquired by range from the [MOTChallenge train archive](https://motchallenge.net/data/MOT17/) under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Credit Dendorfer et al. and the MOT16 footage credited on the official listing. The [subset fetcher](scripts/mot13.py) verifies ZIP CRC and records SHA-256. MOT17-13-FRCNN is 1920 × 1080 at 25 fps. Files total 6,770,629 bytes including GT and seqinfo. Context 1 precedes frames 2–13 and 376 precedes 377–388. Use the same class and ignore rules as [Phase 4](EVALUATION_METHODS.md).

```powershell
$env:PYTHONPATH = 'src'
$py = '.\.venv\Scripts\python.exe'
& $py scripts/mot13.py
& $py -m edgevision.followup.trials --validation
& $py -m edgevision.followup.trials
& $py -m edgevision.followup.scheduler_review
& $py -m edgevision.followup.report
& $py -m edgevision.dashboard.scenarios
& $py scripts/launch.py
```

The collector skips completed runs. A partially completed run must use the same snapshot. Every block uses a fresh session. For the optional 96-frame workload, keep the launcher running and run the following in a second PowerShell window at the root with no other replay active.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m edgevision.followup.pressure
```

Reproduce the captured observations from their records. Do not expect identical timings on a fresh run. Screenshots document a particular browser session. The pressure test is validation-only. Its extra status probes are separate diagnostic traffic.
