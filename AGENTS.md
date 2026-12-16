# EdgeVision project instructions

## Scope and sources

- Follow the user's current task and preserve all six academic originals under `docs/`. Never regenerate, rename, edit or publish them. They contain personal identifiers and are ignored locally.
- Use `docs/04_Technical_Project_Briefing.docx` as the primary implementation specification. Read [the design](ARCHITECTURE.md) and [the plan](IMPLEMENTATION_PLAN.md) before changing behavior. Record deviations and their rationale there. If the briefing is absent from a checkout, identify any spec decision that needs the original.
- Work within the requested phase. Keep this a zero-cost local Windows project for 16 GB RAM and an RTX 3060 Laptop GPU with 6 GB VRAM. No paid APIs, hosted inference, cloud processing or extra hardware.
- Use a project-local `.venv` and its Python for installs and tests. Leave global packages alone. Avoid implicit downloads, telemetry and external services. Review licenses before acquiring assets. Keep weights, footage, annotations and raw logs local.
- Use Python, OpenCV, one frozen local pretrained YOLO, FastAPI and Streamlit. Prefer short typed functions, descriptive names and explicit units. Keep HTTP, inference, pure algorithms and presentation separate. Explain non-obvious choices in language a student can defend in a viva.

## Invariants

- Treat implemented inspection mapping and deferred recovery as unproven research proposals. Record spatial provenance and uncertainty. Unassessed pixels imply no safety or recall guarantee.
- Never let deferred work extend a live deadline, consume a live reservation or rewrite a live result. Use bounded historical retention, exact frame keys, separate caps and versioned historical outputs. Give live work priority.
- Review DDS, MacEdge and ZoomPatch before any novelty claim. B2 is a confidence-only baseline.

- The camera keeps a bounded cache of exact originals. Never replace an expired frame with a newer frame. Validate every identifier, rectangle, byte limit and deadline.
- Preserve independent confidence and motion triggers. Track every distinct proposed region, including failures. Inconclusive or missing evidence stays unresolved. A detection score is not a truth probability.
- Measure both directions, including control traffic and failures. Count queueing and processing time. Keep late results out of finalized decisions.
- Use authorized footage only. No identification of people or live traffic-control decisions. Keep services on loopback.
- Use sequence-disjoint validation and test data, independent annotations and identical paired conditions. Freeze settings before test. Keep reference detections separate from labels.
- Never invent results or claim novelty from summaries. Distinguish synthetic fixtures, literature values, hypotheses and measured runs. Report negative results and limitations.

- Use one frozen model across B0/B1/B2/P/A1/A2/A3. Keep the demo port local, preserve exact paired frame IDs and keep replay results separate from held-out evaluation.
- Include rejected and late messages in reports. Keep emulated link waits separate from measured HTTP. Test dynamic links, immutable live closure and idle-only historical polling before changing scheduling.
- Keep the four requirements files aligned with the isolated interpreter. Review history and ignore rules before staging. Never publish branches without explicit user approval.

## Verification

Add focused pytest tests with each behavior. Use fake clocks and detector doubles for deterministic tests. Keep real weights and GPU tests opt-in. Once tests exist, run `.\.venv\Scripts\python.exe -m pytest -q` from the root. Record what ran, failures and skipped checks. Review Git status for unintended assets and update affected docs before handoff.
