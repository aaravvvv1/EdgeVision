# Seven-minute faculty demonstration

## Running order and speaking roles

| Time | Lead | Screen and explanation |
| --- | --- | --- |
| 0:00–1:30 | Camera | State the bandwidth problem. In **Live replay** choose traffic.mp4, P, stride 15, 2 Mbps up, 5 down, RTT 20 ms, live 1000 ms, budget 600000 B, preview 480 quality 45 and overlay on. Press **Start**. Point to the RTX GPU, server input, **Camera & crops** and **Link timing**. Distinguish JPEG bytes, measured HTTP and the extra emulated waits. |
| 1:30–2:30 | Server | Once replay completes, switch to **Faculty demo**. State that the detector is scripted. Run A and B. Show the exact request, the two JPEGs and the refused candidate. |
| 2:30–4:30 | Server | Run C, then D. Pause on D. Point out the server's rectangle, ACK, original eviction, retained bytes, crop transmission and the separate revision. Show the live result on the left. |
| 4:30–5:15 | Evaluation | Run E. Point to the expiry reason, evicted original and zero historical crop POST bytes. No substitution is permitted. |
| 5:15–7:00 | Evaluation | Open [results](FINAL_RESULTS.md) and the [historical graph](runs/phase5/derived/historical.png). Quote the 88.78% high-rate byte saving with lower F1, FIFO's advantage, and 19 historical gains per repeat at extra cost. Finish with the sample, safety and timing limits. |

**Backup if live equipment fails.** Open the genuine [video screen](runs/phase6/screens/Live.png), [camera view](runs/phase6/screens/Camera.png) and [timing](runs/phase6/screens/Link.png) from the local evidence folder. Then step through [A](runs/phase6/screens/A.png), [B](runs/phase6/screens/B.png), [C](runs/phase6/screens/C.png), [D](runs/phase6/screens/D.png) and [E](runs/phase6/screens/E.png). Identify these as saved scripted outcomes. Use [recorded event JSON](runs/phase6/faculty), [Phase 4 table](runs/tables/profile-mode.csv) and [Phase 5 table](runs/phase5/derived/arms.csv) offline. The private backup mirrors these relative paths under private. Do not project the academic originals or personal folders.

## Exact controls

From the EdgeVision root in PowerShell, run the existing launcher.

```powershell
.\.venv\Scripts\python.exe scripts\launch.py
```

Wait for the local console at http://127.0.0.1:8501. Use **Faculty demo** at the top. A saved example opens when available. Choose each letter and press **Run scenario** for a fresh exchange. These lessons run a separate local scripted detector on a geometric test card. Every request, delay, cache action and revision is executed. The detector scores are scripted. This is protocol evidence only.

1. **A · Request a sharper crop.** At 5 Mbps, identify the uncertain center target. The server requests a padded rectangle. The camera returns the native crop. Show the accepted live prediction and zero historical bytes.
2. **B · See a budget refusal.** The preview fits a 20,000-byte budget. The crop estimate exceeds what remains. Open the region details and identify the byte refusal. The candidate has unresolved evidence.
3. **C · Restore the link.** The 0.5 Mbps uplink leaves insufficient time for the crop. The live decision closes. The camera acknowledges retention and the server waits. The scenario restores 5 Mbps automatically and polls while idle. Point out the two different version labels and the separate historical byte counter.
4. **D · Keep a region after eviction.** The same constrained replay replaces the full frame with a different blank source in a one-frame cache. A cropped copy survives. The historical inference uses only that exact region. The left card is the saved illustration of version zero. The historical box on the right cannot change the past live answer.
5. **E · Let retained pixels expire.** The 500 ms region lifetime elapses after acknowledgement. The next poll expires the job. Explain why no newer frame can supply the old pixels. Retained pixel size is measured at acknowledgement.

Open **How to read the inspection map** and **Inspect the region and recorded messages**. Explain that accepted predictions can be wrong. Blank space is unassessed. Distinguish a time refusal, byte refusal, request-count refusal and an inconclusive inspection.

## Real detector and research evidence

Return to **Live replay**, select the local traffic example or bundled bus image, choose P or A2, and select **Start**. Inspect the original coordinates, reason, estimates and communication history for one region. Optional history uses **Defer unresolved regions** and **Retain regions** before starting. For a constrained replay try 1 Mbps up and 600 ms. After completion change uplink to 5 Mbps and use **History → Poll historical queue** promptly in the same session. Availability and predictions vary. The fixed synthetic scenarios provide a repeatable explanation when real video has no eligible region.

Show the [Phase 5 graph](runs/phase5/derived/historical.png) and the [frozen Phase 4 table](RESULTS_SUMMARY.md). Mention that the new results come from a single additional sequence. Report the extra traffic, lower admission rate and new false positives. End with Ctrl+C in the launcher. If launch fails check ports 8000 and 8501, the local weights and the GPU test. The [evidence index](PROJECT_EVIDENCE.md) links the captured examples.
