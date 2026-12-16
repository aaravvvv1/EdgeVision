"""Read-only cross-checks against the frozen run and diagnostic counters."""
from collections import Counter
from pathlib import Path
import json
import statistics

import pandas as pd

from .analysis import covers, OUT
from .metrics import truth, match, live, result_files
from .runner import digest, FROZEN_SPLIT, dataset, write
from ..common.geometry import iou


def audit():
    manifest = Path("data/splits/mot.json")
    assert digest(manifest)==FROZEN_SPLIT
    dataset(manifest)
    counts, failure, waits = Counter(),Counter(),[]
    for row in result_files(Path("runs/held")):
        t = row["report"]
        result = t.get("result",{})
        f = t["frame"]
        assert t["total"] == t["uplink"]+t["downlink"]
        if row["mode"]!="B0":
            assert t["total"] <= f["policy"]["budget"]
        if t.get("error"):
            failure[row["mode"]+" "+t["error"].split(":")[0]] += 1
        if result:
            assert all(f[k]==result[k] for k in ("frame_id","camera_id","admitted_ns","variant"))
            assert result["revision"]==0 and result["complete"]
        for e in t["events"]:
            if e["path"] not in ["/frames","/crops"]:
                continue
            if e.get("blocked"):
                assert e["blocked"]=="up" and "dispatch_ns" not in e
                continue
            assert e["received_ns"] >= e["dispatch_ns"]+e["http_ns"]
            for direction in ("up","down"):
                cfg = e[direction+"_profile"]
                ms = (e[direction]/125)/cfg[direction+"_mbps"]+cfg["rtt_ms"]/2
                nominal = e[direction+"_transfer_ms"]+e[direction+"_propagation_ms"]
                assert abs(ms-nominal)<1e-7
                waits.append(e[direction+"_wait_ms"]-ms)
            counts["exchanges"] += 1
        if row["mode"]!="P" or not result:
            continue
        seq,n = row["seq"],row["frame"]
        valid,ignore,_ = truth(seq,n)
        previous = truth(seq,n-1)[0]
        hits = match(live(t),valid,ignore)[0]
        initial = match([b for b in result["initial"] if b["confidence"]>=.5],valid,ignore)[0]
        regs = {r["roi_id"]:r for r in result["regions"]}
        for k in valid.keys()-initial.keys():
            if k in previous and iou(previous[k],valid[k])>=.95:
                counts["stable_box"] += 1
                counts["no_motion_cover"] += int(not any(
                    covers(reg["rect"],valid[k]) and reg["motion"] for reg in regs.values()))
                counts["still_missed"] += int(k not in hits)
        for k in hits.keys()-initial.keys():
            counts["gain_"+regs[hits[k]["source"]]["reason"]] += 1
        for reg in regs.values():
            if reg["state"] in ("expired","recovered","inconclusive"):
                counts["request_"+reg["reason"]] += 1
        counts.update(result["fusion_rejections"].values())
    q = pd.Series(waits)
    data = json.loads(Path("runs/contention/probe.json").read_text())
    contention = {}
    for overlap in (False,True):
        rows = [r for r in data["rows"] if r["overlap"]==overlap]
        contention[str(overlap)] = dict(concurrent=sum(r["concurrent"] for r in rows),
            timely=sum(r["report"]["client_timely"] for r in rows),
            median_ms=statistics.median(r["report"]["transaction_ns"]/1e6 for r in rows))
    report = dict(counts=counts,failure=failure,wait_error_ms=q.describe(percentiles=[.5,.95]).to_dict(),
                  contention=contention)
    print(json.dumps(report,indent=2))
    write(OUT/"audit.json",report)


if __name__=="__main__":
    audit()
