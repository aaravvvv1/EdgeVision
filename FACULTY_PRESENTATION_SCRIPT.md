# Seven-minute presentation script

## 0:00–0:45 · Home

“A camera may see much more detail than its connection can deliver in time. Sending every large frame can miss a deadline. Sending only a small image may erase useful detail. Can we send a small view first and ask for detail only where it matters?”

Trace the live diagram, then the lower historical path. “YOLO predicts objects. EdgeVision controls which pixels move, what stays at the camera and how we report incomplete inspections. Both processes run here. The HTTP exchanges are real and the link restrictions are emulated.”

## 0:45–2:00 · Image Analysis

Upload bus.jpg from the installed Ultralytics assets or click **Use sample image**. Select **Fast Network**, P, then **Analyze Image**.

“Here is the original, the JPEG received by the server and the fused predictions. A still has no earlier motion evidence.” Expand **Detection, region and inspection details → Requested regions**. Show a crop, confidence and outcome. “An inspected region can remain unresolved. An unmarked area can still hide an object.”

Click **Compare Transmission Methods**. “B0 sends a full JPEG. B1 stops at a preview. B2 adds confidence requests. P can also use motion on video. These runs share the same decoded pixels.” Read the current bytes and delivery flags. Avoid accuracy claims. If the full JPEG misses the deadline, explain why the percentage is unavailable.

## 2:00–3:00 · Network Communication

Select the image P record. Start **Play** and **Pause**. Select a message under **HTTP transaction inspector**. “The camera posts a preview. The reply can specify coordinates and a size cap. Only the camera initiates a connection. It posts the matching crop. The reply can carry the live decision.”

Show the sizes, direction, HTTP status and JPEG breakdown. “The arrows replay completed messages. A diagnostic read has a separate cost. The local HTTP time includes server handling. Emulated waiting adds delay.” Show the event CSV option.

## 3:00–4:15 · Video Analysis

Upload traffic.mp4 or select **Use sample video**. Set P, **Very Slow Network**, **Recover earlier unresolved regions**, and **Advanced Settings → Sample every N frames** to 4. Use selected regions. Start. Switch to **Fast Network** after the first sample. As soon as the summary appears click **Poll historical queue**.

“Each new admission takes the current settings. We do not reopen a closed live decision. A later inspection can create a separate historical outcome.” Show an earlier revision if available. Otherwise read the actual queue status. Select a later sample and open **Review detections, regions and motion → Motion evidence**. “Change between frames is a clue. It can also be camera motion. The export shows only sampled frames.”

## 4:15–5:45 · Project Demonstration

“This controlled test card uses a scripted detector to make the protocol repeatable.” Select **D · Keep only the region → Run Demonstration**. Point to the left live result, the transfer steps and the storage bars.

“The live time allowance ran out. The server asked the camera to keep this region. The camera acknowledged it. Another frame then occupied the only full-frame slot. The left card is an archived illustration. Only the selected original pixels remained available to the historical worker. We checked the camera, frame, admission, region and pixels. The later reply created a new revision. Fetching the live decision again proved it was unchanged.”

Show **View Network Communication** and the historical crop message. If time permits, run E to show expiry without substitution. A, B and C separately show live success, a data refusal and delayed recovery.

## 5:45–7:00 · Research Results

Switch between Phase 4 and Phase 5 and show their verified graphs. “On the evaluated 5 Mbps block, P used 88.78% fewer application bytes than B0. F1 fell from 0.4691 to 0.4463. FIFO produced 100 live gains versus 43 for P across profiles. Motion contributed little. No method delivered a timely result on the lowest profile.”

“On one additional sequence, 24 frames repeated twice, managed frames versus selected regions used 47.46 versus 8.41 MiB peak cached pixels. Completed historical inspections rose from 96 to 126. Gains rose from 24 to 38 pooled observations. Median delay increased from 4.59 to 7.12 seconds and historical traffic increased about 34.1%. Repeated observations can refer to the same person.”

“Our contribution is the integration of inspection reporting, selective retention and delayed recovery with immutable live results. These small local studies cannot establish universal superiority, physical WAN performance, global novelty or safety.”

## Likely questions

- **Why store pixels at the camera?** The original may leave the cache before the connection improves. A small copy may survive longer under the same memory ceiling.
- **Can the server get the wrong frame?** An identity mismatch or expiry prevents substitution. The camera must have exact evidence.
- **Does a new prediction prove a gain?** Only an independent label can confirm a correct match.
- **Why did traffic rise?** More eligible regions survived and were inspected, which required additional messages and crops.
- **Why retain FIFO?** It is an important baseline and outperformed the adaptive strategy on measured live gains.
- **Will this control road traffic?** No. This is a local engineering and research demonstration.
