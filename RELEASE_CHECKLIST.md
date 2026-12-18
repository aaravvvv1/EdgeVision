# EdgeVision v1.0.0 acceptance record

## Final application acceptance · 18 December 2026

Local release candidate on final-ui. Feature work is frozen. These checks supersede the UI instructions and pending publication steps in the historical Phase 6 record below.

| Gate | Final result |
| --- | --- |
| Startup, conflict and shutdown | Three PowerShell headless launches on 8000/8501 with warm-up and actual Chrome application checks. A second Python launch correctly refused occupied 8000. Ctrl+C stopped both services. No remaining listeners on those ports. The automatic browser opening path was checked in Phase 6. |
| Six pages and input | Chrome at laptop scale. Real file chooser inputs for bus.jpg and traffic.mp4. Reanalysis, clear, page changes, reload, custom settings, saved replay lab, pause, resume, stop, replay and reset exercised. [Screens](runs/final-ui/screens) |
| HTTP and downloads | Observed HTTP 200 frame, crop, history and diagnostic paths. Verified both directions, manual filters, pause/replay and selected-message details. Confirmed 20 downloaded artifacts, including 16 decodable AVI frames, reconciled CSV and JSON, and two original study graphs. [Measurements](PROJECT_EVIDENCE.md) |
| Mechanisms | All seven modes, motion grids, exact original and region retention, byte and deadline constraints, inspection overlays, separate historical revision, scripted A through E and immutable live responses. |
| Full local tests | 172 deterministic tests passed in 33.75 s. Separate tests/gpu_yolo.py passed in 7.68 s. No failures or skips. pip check succeeded. All 72 distributions matched the four lists. |
| Evidence | Verified 175, 236, 56 and 28 entries in overlapping inventories. Isolated regeneration checked 19 table/audit files, 17 PNGs and 17 parsed SVGs. Matched all 3,048 private files against the original verified backup including six originals. |
| Known limits | No critical defect left reproduced. The former historical processing error below remains disclosed. This is a bounded single-laptop check. Fresh installation, arbitrary third-party codecs, WAN behavior and hard real-time guarantees remain unverified. |

### Repeated workload

The [final workload](runs/final-ui/workload.json) used one packaged bus image and three traffic samples per configuration with a 5 Mbps symmetric emulated link, 20 ms RTT, 2,000 ms deadline and stride 21. All 28 client deliveries were timely in 11.484 s. The server reported no POST errors. The camera and server agreed on 1,106,836 B uploaded and 52,890 B downloaded. There were 60 crop requests. Eight of 84 motion-bearing candidate observations were inspected. This does not establish accuracy. The earlier 600-second study of runtime behavior remains separate.

Peak sampled resident bytes were 1,454,956,544 for the API, 186,339,328 for Streamlit and 145,883,136 for the workload client. Peak reported tensor allocation was 78,281,728 B. Peak sampled original storage was 2,624,400 B. RSS excludes unobserved peaks. GPU tensor allocation excludes driver and other process memory. No virtual environment, model or dataset is part of the Git release.

### Publication gates

- [x] Confirm accepted be24b3f, unchanged private GitHub branches and main at acbf49c, fast-forward ancestry and no existing tag at preparation time.
- [x] Verify functionality, dependency compatibility, measured examples, limitations, guides and local evidence. No manuscript or further application features.
- Check the post-commit [backup receipt](RECOVERY.md) against the local HEAD before any publication. The receipt lives outside Git to avoid a self-referential commit hash.
- [ ] Obtain explicit approval to push only final-ui to the private remote. Immediately before pushing recheck privacy, branch tips, clean working tree, diff for secrets and ancestry. Never force-push.
- [ ] After separate approval, fetch and fast-forward main only if unchanged and ancestral. Stop for review if it diverged or repository rules require a pull request. Preserve phase-6. Verify main and local HEAD match.
- [ ] Obtain explicit authorization to create and publish the annotated v1.0.0 tag and any GitHub release. Check both local and remote names again. Never move an existing tag. Use [release notes](CHANGELOG.md). Keep private evidence and local backups off GitHub.
- [ ] Obtain supervisor confirmation of the formal title. Review licenses, permissions, citations and university submission requirements separately.

## Historical Phase 6 checkpoint

17 December 2026 · private local release candidate · feature scope frozen

## Engineering checks

| Gate | Result and evidence |
| --- | --- |
| Local launcher and shutdown | Three successful cycles on 18000/18501 via the PowerShell and Python entry points, including browser auto-open and headless runs. Ctrl+C released both listeners. Existing 8000/8501 listeners were preserved. Default-port conflict returned an actionable message. |
| Camera, API and detector | Local YOLO11n CUDA inference, three video frames across all seven modes, all 21 timely. Two five-frame browser passes on traffic.mp4 completed, including pause and resume. |
| UI and inspection | Chrome reloads, replay, tab navigation, network timings, region explanations, saved records and underlying real JPEG examples checked. [Screenshots](runs/phase6/screens) |
| Synthetic teaching cases | Two fresh exchanges per letter. A live recovery, B budget refusal, C deferred revision, D retained pixels after eviction, E expiry without a crop. All ten live snapshots unchanged. [Records](runs/phase6/faculty) |
| Contention and expiry | [Extended workload](runs/phase6/soak-summary.json) and [post-fix check](runs/phase6/postfix-video.json) below. Separate temporary scripted outage produced a failed exchange with no confirmed delivery. Offline UI regression disables Start. |
| Automated verification | 144 deterministic tests passed in 22.71 s, including six new regression cases. CUDA test passed separately in 11.28 s. No failures or skips. pip check passed and all 72 installed distributions matched four pinned files. |
| Research integrity | 175 Phase 4 entries, 236 wider guard entries and 56 Phase 5 entries passed, with overlap. Six documents, checkpoint, sample clip, both split manifests and all subset members checked. Regenerated 19 table/audit files and 17 PNGs byte-identically, parsed 17 SVGs. [Procedure](REPRODUCIBILITY.md) |
| Handoff | [Installation](INSTALLATION_GUIDE.md), [operator guide](USER_MANUAL.md), [faculty workflow](FACULTY_DEMO.md), [results](FINAL_RESULTS.md), [limitations](LIMITATIONS.md), [backup and restoration](RECOVERY.md). Fresh hardware installation untested. |

## Ten-minute bounded workload

The isolated launcher served repeated MOT17-02 validation frames 2–16, primed on 1. P used a 60,000-byte live limit, 600 ms, four rotating emulated uplink/RTT pairs (2/20, 1/80, 0.5/150, 5/20 in Mbps/ms), 5 Mbps down and an independent 12 MB history allowance. Collection was a single continuous serial camera workload with periodic concurrent probes. Other local tasks and a pre-existing EdgeVision instance were present. This is engineering evidence with repeated frames.

| Measure | Recorded result |
| --- | ---: |
| Duration | 600.032 s |
| Attempted / server closed | 950 / 950 |
| Server timely / client timely | 946 / 944 |
| Missing timely delivery | 6 |
| Live POST HTTP errors | 3, all 410 |
| Granted live crops | 2,219 |
| Live POST bytes / detected overruns | 24,366,262 / 0 |
| Retention control / idle polls including crop exchanges | 586,430 / 2,074,596 B |
| Overlap probes yielding to live work | 115 / 115, 19,338 B |
| Idle polls | 154 recovered, 82 inconclusive, 1 processing error |
| Peak sampled camera / API RSS | 79,974,400 / 1,472,831,488 B |
| Peak model tensor allocation | 77,056,512 B |
| Device-wide observed usage | 454 MiB of 6,144 MiB, shared |
| Peak original / retained regions / combined | 6,220,800 / 1,843,518 / 8,064,318 B |
| Combined raw allowance | 49,766,400 B |
| Maximum pending jobs / record count | 32 / 64, both at cap |

All POST bodies including the extra probes reconciled to the server's 24,895,375 bytes up and 2,151,251 down. Five attempts ran beyond 600 ms including the three expired crop responses and two late deliveries. One additional upload was prevented by the remaining allowance and missed delivery. The original historical failure at zero-based attempt 831 returned a generic processing error. Its exact cause was not captured. The remaining workload continued. The identical raw record remains available. Resource samples exclude unobserved transients and are not a machine-wide RAM peak.

The workload began before the final validation and error-reporting changes. A focused synthetic timeout regression now verifies an explicit expired revision. No complete formal rerun was needed. On the final build an additional real three-frame video replay at 1 Mbps and 600 ms generated three HTTP 410 live failures. After restoring 5 Mbps, all nine historical grants had pixels, including six from evicted originals. Eight revisions were recovered and one inconclusive. All three version-zero responses remained identical. There were no accuracy labels in this check.

## Release gates

- [x] Freeze scope. No unresolved critical failure reproduced. No architecture, scheduling or scoring changes.
- [x] Confirm private remote, accepted phase-5 push and local ancestry through every development branch. Main was acbf49c at verification.
- [x] Prepare the local restore procedure. Record post-commit bundle verification and SHA-256 inventory outside Git so the release can include its own final commit.
- Verify the release tip against VERIFIED.json in the backup root. The earlier 00d4c0a bundle is retained only for provenance. Its Windows checkout can change the protected evaluation placeholder's line ending. Use the top-level bundle for recovery.
- Phase 6 was subsequently accepted and pushed to its private branch. The current approval gates above govern final-ui, main and the release.
- [ ] Supervisor decision on academic title. Review applicable university and third-party terms before distribution. Manuscript and final academic submission require separate instructions.
