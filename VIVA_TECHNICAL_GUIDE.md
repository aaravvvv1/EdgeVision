# EdgeVision viva guide

## Explain the system from the first screen

Open **Home → How the Backend Works**. For a six-minute rehearsal choose **Start Faculty Demo** and read the [speaking notes](FACULTY_PRESENTATION_SCRIPT.md). The paths below start in src/edgevision.

| Faculty question | Simple explanation | Implementation |
| --- | --- | --- |
| What is running here? | Streamlit draws the pages. The camera is a program on this laptop. A separate FastAPI process loads the model. | dashboard/app.py, dashboard/images.py, dashboard/video_worker.py, server/server.py create_app |
| What is an endpoint? | A named operation on the server. For example the camera posts a JPEG and a description to /frames. The response can ask for a crop. | camera/camera.py Client.run and server/server.py frames, crops |
| Why keep the original? | JPEG compression loses detail. A requested rectangle must be cut from the correct original. Enlarging a preview cannot recreate lost pixels. | camera/frame_cache.py FrameCache.put/get and camera/encoding.py preview, jpeg, make_crop |
| What does YOLO provide? | The frozen network predicts object classes, rectangles and confidence scores. A score is not independent proof. | server/detector.py Yolo.predict |
| How is an area chosen? | Weak predictions and unexplained motion produce proposals. Scheduling considers cost and remaining time. The camera converts fractional coordinates to original pixel bounds. | server/candidate.py generate, server/scheduler.py schedule, common/geometry.py crop_pixels |
| Why might a crop add nothing? | It may contain a duplicate or only part of an object. Initial and crop scores can be for different classes. | server/fusion.py restore and combine |
| How can the old patch survive? | The camera copies a selected slice under the original identity before eviction. The original and the slice have separate storage limits. Exact equality is checked before JPEG transmission in case D. | camera/retention.py RegionStore.keep/serve and dashboard/scenarios.py run |
| Who starts a later inspection? | The idle camera polls. The server replies with a matching grant. The camera sends an older crop if available. The new revision is separate. | camera/deferred.py HistoryClient.poll, server/deferred.py Archive.poll/finish |
| Why does the animation pause? | It replays recorded application messages for teaching. A crossed link means a transfer is unconfirmed. Open Technical Mode to inspect the underlying evidence. | dashboard/protocol.py messages and dashboard/conversation.py playback |

**Three evidence types.** The tour uses real YOLO on bus.jpg, scripted cases on a geometric fixture with road-photo illustrations, and independently annotated frozen studies. Never describe the road illustration as the pixels recovered by the scripted detector. The inspection map reports work performed, not complete coverage of people.

## Questions at the six-page dashboard

- **Where does YOLO run?** A separate FastAPI process loads the frozen checkpoint once. The Streamlit process represents the camera and the viewer. Both processes use the same laptop. A, B, C, D and E use a separate scripted loopback fixture.
- **Who initiates an inspection?** The camera initiates HTTP. The server returns coordinates in a reply. The camera checks identity before serving exact pixels. For history the camera polls when idle.
- **What does the arrow prove?** It replays measured application messages from a completed exchange. It cannot establish packet overhead or WAN performance. An upload blocked before dispatch has no confirmed response.
- **What is a recovery?** The UI reports a model outcome. Only matching independent annotations can establish genuine gains. A single still has no temporal motion.
- **What must stay unchanged?** The live result is finalized before history. D compares exact stored pixels, verifies identity and fetches the live result again. E allows expiry. A later frame is ineligible.
- **Which limitations matter?** FIFO won the original live gain comparison. Motion contributed little. Selective storage increased historical traffic and delay. See [measured tables](FINAL_RESULTS.md) and [script](FACULTY_PRESENTATION_SCRIPT.md).

## Three speakers

1. The camera lead explains why full JPEG transfer is expensive. Demonstrate a 480-pixel preview and the padded crop. In D the original rectangle [140, 84, 660, 396) has 520 × 312 pixels. Multiplying by three BGR channels gives 486,720 retained bytes. The transmitted JPEG and control messages have different sizes.
2. The server lead traces independent proposal triggers, the request cap, admission estimate, fusion and immutable live closure. Explain why an uncertain prediction can motivate a crop and why a high score still needs labels. Show one late or refused request and the separate revision.
3. The evaluation lead distinguishes labels, protocol recoveries and new ground-truth matches. Quote the high-rate byte and F1 trade-off, the FIFO counterexample, the two repetitions and extra historical false positives. Describe the single-laptop and sample limitations. Use the [timed presentation](FACULTY_DEMO.md).

**What problem are we solving?** A small JPEG preview saves bandwidth but can hide useful detail. The server can request a sharper region. If time or bytes run out, the system can record exactly where inspection stopped and revisit selected pixels later.

**What runs where?** OpenCV at the camera keeps the current image, makes previews and crops, and calculates motion. FastAPI on loopback receives JPEGs. A single worker runs the frozen YOLO11n model on CUDA. Streamlit displays the results. This laptop emulates two endpoints. There is no WAN, hosted inference or detector training.

**How does the camera find the right pixels?** A camera session, frame number, admission timestamp and ROI identify one region. Convert the normalized request into original half-open bounds, rounding outward. A box from x=10 through x=29 has width 20 and exclusive end 30. Restore a crop detection by adding the original left/top offset. Recheck all keys and rectangle bounds. An unavailable image produces an explicit failure.

**Why two triggers?** A weak box can signal uncertainty. Motion tiles can propose an area even with no box. The 16 × 16 grid uses thumbnail changes after uniform brightness compensation. Camera movement and shadows can trigger wasted work. Stationary misses can escape both triggers.

**Why did FIFO do well?** P rewards uncertainty and divides by estimated cost. Very small low-score boxes often rise to the top. A2 keeps proposal order under the same feasibility checks. Small crops can truncate people. Every extra crop incurs another round trip and inference. See [observations](FINAL_RESULTS.md). No new model was trained.

**How does retention work?** Live version zero closes first. The camera asks for a bounded plan. Up to three eligible padded rectangles are offered. The camera either copies native BGR pixels or confirms existing full-frame availability. Only acknowledged IDs compete for the historical queue. A 100 × 200 crop takes 60,000 raw pixel bytes. Pixel accounting excludes Python overhead. A bounded store refuses additional regions when full.

**Why store raw pixels?** This preserves the original sample and yields the same quality-95 JPEG as extracting it later from the original. The crop includes the original proposal padding. More context can help recognition and costs more memory. No discarded surrounding scene can be recovered.

**How is history kept separate?** A poll occurs between live jobs. The server validates the lease and coordinates before running inference. Historical detections are fused into separately numbered revisions. The live snapshot is checked again. Priority cannot interrupt a GPU operation already running.

**What counts as success?** A surviving crop prediction is a software outcome. A genuine gain needs an annotated pedestrian unmatched in the baseline and matched afterward at IoU ≥ .50. IoU divides intersection area by union area. Precision measures true positives among predictions. Recall measures true positives among labeled objects. F1 balances both. AP integrates ranked detection quality. A missed live deadline scores as no live detections.

**What is defensible?** We measured how a refusal map, exact retained pixels and separate history behave together under explicit resource limits. Region retention improved historical coverage on one extra video and increased traffic. We have no evidence for general superiority, user comprehension, safety, hard real-time behavior or worldwide novelty.
