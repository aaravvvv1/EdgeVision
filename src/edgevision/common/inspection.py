"""Candidate processing measures. No object-accuracy inference."""

from collections import Counter

COLORS = {
    "request_limit":"#8E4C25",
    "not_assessed": "#5b6474", "accepted_preview": "#00afab", "requested": "#fcd34d",
    "recovered": "#2563eb", "inconclusive": "#a78bfa", "budget_skipped": "#f97316",
    "deadline_skipped": "#e11d48", "expired": "#92400e", "processing_error": "#c026d3",
    "communication_error": "#7f1d1d",
}


def summarize(regions):
    counts = Counter(r["state"] for r in regions)
    total = len(regions)
    inspected = counts["recovered"] + counts["inconclusive"]
    return dict(candidates=total, inspected=inspected, unresolved=total-counts["recovered"],
                budget_skipped=counts["budget_skipped"], deadline_skipped=counts["deadline_skipped"],
                completion=inspected/total if total else None, states=dict(counts))


def records(report):
    result = report.get("result", {})
    frame = report["frame"]
    rows = []
    for box in result.get("initial", []):
        if box["confidence"] >= report["config"]["settings"]["accept"]:
            rows.append(dict(state="accepted_preview", rect=box["rect"], label=box["label"]))
    for r in result.get("regions", []):
        state = r["state"]
        if state == "error":
            state = "processing_error"
        if state == "expired" and report.get("error") and not r.get("received_ns"):
            state = "communication_error"
        rows.append(dict(r, state=state, label=r["roi_id"]))
    return dict(camera_id=frame["camera_id"], frame_id=frame["frame_id"],
                background="not_assessed", layers=rows,
                summary=summarize(result.get("regions", [])))
