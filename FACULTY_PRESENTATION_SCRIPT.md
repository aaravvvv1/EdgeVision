# Six-minute faculty presentation

Launch `.\Start-EdgeVision.ps1` from the project root. Choose **Home → Start Faculty Demo**. Use **Next** at the top to advance the talk. **Previous** revisits the same measurements. **Speaker notes** gives you a prompt. The arrows in the communication player have separate controls.

## 0:00–1:00 · Steps 1–3 · Why a road camera needs a choice

“Imagine a pedestrian stepping beside a bus. The camera sees the whole road in detail. Sending that detail every time can make a decision arrive late. Shrinking every image can hide a small object.”

Point to the conventional path. “A full JPEG sends the sky, road and vehicles together. EdgeVision starts with a small view. The server can reply with coordinates for a closer look. The camera always starts each exchange.”

“The detector is YOLO. Our system decides what information to send, what the link can carry in time and what might be worth saving for later.”

## 1:00–2:40 · Steps 4–6 · Show actual inference

Step 4 runs the installed bus image once per method through the camera and local GPU server. Allow a moment for processing. “The original stays at the camera during selective analysis. The server first sees a compressed JPEG. These are predicted labels and scores. There is no earlier frame for motion.”

On step 5 press **Play**. Use **Previous Step** or **Next Step** to pause on an interesting message. “The arrows replay completed requests and replies. The server can ask for a rectangle in its response. The next camera request carries the crop.” Read the real byte count. If a crop adds no accepted object, explain that inspection took place and the area remains unresolved. A changed label and a higher score cannot establish improved accuracy.

Step 6 compares the same source pixels. “B0 sends the full image. B1 sends only a preview. B2 follows uncertain predictions. P ranks requests under the available time and data. Preview alone may cost less. We need independent labels to judge quality.” Read the chart and mention any missed delivery. A refusal with zero bytes cannot count as savings.

## 2:40–3:10 · Step 7 · A deliberate refusal

“Now we are replaying a controlled test. The street picture is an illustration. The detector is scripted and the local messages are real. Here the preview fits but another request would exceed the remaining data allowance. The area stays unresolved.”

This is a byte limit. The next test uses a slow connection and a time limit.

## 3:10–4:55 · Steps 8–9 · The principal contribution

Pause on **Save only what matters**. Point at the three views in order.

“On the slow connection there was too little time for the closer look. The camera asked the server which detail to save. The camera copied that patch from the original pixels. Then another frame replaced the entire original in the active cache. The saved patch survived.”

Read the measured bars. “This controlled example held 1,152,000 bytes in the original and 486,720 in the patch. These are stored pixels. The transmitted JPEG has a different size. A later frame could show another pedestrian, so matching the exact old pixels matters.”

On step 9 follow the same record. “After the connection improved, the idle camera checked for work. The server requested that earlier region in its reply. The camera sent the crop. We got a separate historical result and verified the original live answer again. Every field stayed unchanged.”

If asked about expiry, finish the tour, then open **Project Demonstration → E → Run Demonstration**. Show that missing pixels are never supplied from a replacement frame.

## 4:55–6:00 · Step 10 · What the studies support

“The live study used four held video sources. At 5 Mbps P used 88.78% fewer application bytes than B0, with F1 falling from 0.4691 to 0.4463. Arrival-order scheduling produced 100 live gains versus 43 for P. Motion contributed little. No method delivered a timely result on the lowest profile.”

“The follow-up used 24 frames from one additional sequence, repeated twice. Under selective storage, peak pixel memory fell from 47.46 to 8.41 MiB and completed historical inspections rose from 96 to 126. The 24 versus 38 gains are pooled observations. A person may appear repeatedly. Delay increased from 4.59 to 7.12 seconds and historical traffic rose about 34.1%.”

“Our contribution combines explicit reporting of unresolved regions, selective camera storage and separate historical review. We tested on one laptop with emulated links. The results do not guarantee real-world performance.”

Press **Finish**. For technical questions open **Home → How the Backend Works**. For a live video extension use the [faculty guide](FACULTY_DEMO.md). Stop processing and press Ctrl+C in the launcher.

## Fallback

If local inference is unavailable, identify any [screenshots](runs/faculty-ui/screens) as saved examples. The scripted cases are for protocol verification. Only the frozen studies use independent labels. See the [viva guide](VIVA_TECHNICAL_GUIDE.md) for questions.
