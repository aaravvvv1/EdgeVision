"""Rebuild all held-out tables from immutable block records. No detector calls."""
from collections import Counter
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .metrics import ap, live, match, ratio, result_files, scores, truth
from ..common.geometry import iou
from ..server.fusion import area

LEVELS = list(range(50,96,5))
KEY = ["seq","frame","profile"]
OUT = Path("runs/tables")


def covers(rect,box):
    x,y,r,b = box
    return rect[0] <= (x+r)/2 < rect[2] and rect[1] <= (y+b)/2 < rect[3]


def union(rects):
    """Exact rectangle union area by vertical strips."""
    xs = sorted({x for rect in rects for x in rect[::2]})
    result = 0
    for l,r in zip(xs,xs[1:]):
        end = 0
        for y,b in sorted((y,b) for x,y,a,b in rects if x<=l and a>=r):
            result += max(0,b-max(y,end))*(r-l)
            end = max(end,b)
    return result


def size_bin(rect):
    return "small" if area(rect)<32**2 else "medium" if area(rect)<96**2 else "large"


def inventory():
    data = json.loads(Path("data/splits/mot.json").read_text())
    entries = []
    for seq,item in data["sequences"].items():
        counts = Counter()
        for block in item["blocks"]:
            for n in block:
                valid,ignore,visibility = truth(seq,n)
                counts.update(size_bin(rect) for rect in valid.values())
                counts.update(frames=1,gt=len(valid),ignored=len(ignore),
                              visibility_below_half=sum(v<.5 for v in visibility.values()))
        entries.append(dict(seq=seq,split=item["split"],camera=item["camera"],**counts))
    return pd.DataFrame(entries).fillna(0)


def summarize_frame(row):
    seq,n = row["seq"], row["frame"]
    valid,ignore,_ = truth(seq,n)
    t = row["report"]
    result = t.get("result",{})
    regions = result.get("regions",[])
    boxes = live(t)
    initial = [b for b in result.get("initial",[]) if b["confidence"]>=.5]
    before,prev_false,_,_ = match(initial,valid,ignore)
    hits,false,dup,rank = match(boxes,valid,ignore)
    selective = row["mode"] not in ("B0","B1") and "initial_detection_ns" in result.get("timings_ns",{})
    missed = valid.keys()-before.keys() if selective else set()
    gained = missed & hits.keys()
    removed = before.keys()-hits.keys() if selective else set()
    crop_hits = [k for k,b in hits.items() if b["source"].startswith("r")]
    crop_false = [b for b in false if b["source"].startswith("r")]
    # Re-match the frozen server list to separate fusion changes from late loss.
    server_hits = match(result.get("detections",[]),valid,ignore)[0]
    ranks = {50:rank}
    for level in LEVELS[1:]:
        ranks[level] = match(boxes,valid,ignore,level/100)[3]
    events = [e for e in t["events"] if e["path"] in ("/frames","/crops")]
    sent = [e for e in events if "up" in e]
    up = sum(e["up"] for e in sent)
    down = sum(e["down"] for e in sent)
    assert up+down == t.get("total",0)
    if t["client_timely"]:
        assert up == result["uplink_bytes"] and down == result["downlink_bytes"]
    states = Counter(r["state"] for r in regions)
    done = [r["rect"] for r in regions if r["state"] in ("recovered","inconclusive")]
    layers = t.get("inspection",{}).get("layers",[])
    assert [(r["roi_id"],r["rect"]) for r in regions] == [
        (r["roi_id"],r["rect"]) for r in layers if "roi_id" in r]
    for layer in layers:
        if "roi_id" in layer:
            original = next(r for r in regions if r["roi_id"]==layer["roi_id"])
            expected = original["state"]
            if expected == "error":
                expected = "processing_error"
            elif expected == "expired" and t.get("error") and not original.get("received_ns"):
                expected = "communication_error"
            assert layer["state"] == expected
    width,height = t.get("frame",{}).get("original_size",(1,1))
    estimates = {r["roi_id"]:r["estimated_jpeg"] for r in regions}
    delta = [e["jpeg"]-estimates[e["roi_id"]] for e in sent if "roi_id" in e and e["jpeg"]]
    blocked = any(e.get("blocked") for e in events)
    complete = "delivered" in t and not t.get("error")
    timings = result.get("timings_ns",{})
    final = result.get("finalized_ns")
    elapsed = t.get("transaction_ns",0)/1e6
    failure = bool(t.get("error") or t.get("inspection_error") or not complete)
    deadline = t.get("frame",{}).get("policy",{}).get("deadline_ms",0)
    timeout = blocked or any(e.get("status")==410 for e in events) or elapsed>deadline or (
        "timeout" in t.get("error","").lower() or "initial_timeout_ns" in timings)
    stats = dict(seq=seq,frame=n,profile=row["profile"],mode=row["mode"],gt=len(valid),
        tp=len(hits),fp=len(false),fn=len(valid)-len(hits),duplicates=dup,
        server_timely=int(t["server_timely"]),timely=int(t["client_timely"]),
        timeout=int(timeout),failed=int(failure),blocked=int(blocked),
        client_ms=elapsed if complete else None,attempt_ms=elapsed,
        server_ms=(final-result["admitted_ns"])/1e6 if final else None,
        processing_ms=sum(e["server_ns"] for e in sent)/1e6,
        inference_ms=sum(v for k,v in timings.items() if k.endswith("_detection_ns"))/1e6,
        wait_ms=sum(e.get(d+"_wait_ms",0) for e in events for d in ("up","down")),
        http_ms=sum(e["http_ns"] for e in sent)/1e6,
        motion_ms=t.get("motion_ns",0)/1e6,
        up=up,down=down,total=up+down,offered=sum(e["attempted_bytes"] for e in events),
        get_bytes=t.get("with_inspection",0)-up-down,
        initial_jpeg=sent[0]["jpeg"] if sent else 0,
        offered_jpeg=events[0]["jpeg"] if events else 0,
        motion_bytes=t.get("motion_grid_bytes",0) if sent else 0,
        crop_jpeg=sum(e["jpeg"] for e in sent[1:]),
        estimates=len(delta),residual=sum(delta),abs_error=sum(map(abs,delta)),
        underestimated=sum(v>0 for v in delta),overrun=t.get("budget_overrun",0),
        candidates=len(regions),requests=len(result.get("requests",[])),processed=len(done),
        recovered=states["recovered"],inconclusive=states["inconclusive"],
        request_skips=sum(r["detail"]=="request limit" for r in regions),
        byte_skips=sum(r["detail"]=="insufficient byte allowance" for r in regions),
        deadline_skips=states["deadline_skipped"],expired=states["expired"],errors=states["error"],
        comm_layers=sum(r["state"]=="communication_error" for r in layers),
        process_layers=sum(r["state"]=="processing_error" for r in layers),
        unresolved=len(regions)-states["recovered"],area=union(done)/(width*height),
        motion_regions=sum(r["motion"]>0 for r in regions),
        empty_motion=sum(r["motion"]>0 and not any(covers(r["rect"],v)
                         for v in valid.values()) for r in regions),
        missed=len(missed),gains=len(gained),new_correct=len(crop_hits),new_false=len(crop_false),
        introduced_fp=sum(b not in prev_false for b in false) if selective else 0,
        lost=len(removed),fusion_lost=len(before.keys()-server_hits.keys()) if selective else 0,
        rejected=len(result.get("fusion_rejections",{})),
        covered=sum(any(covers(r["rect"],valid[k]) for r in regions) for k in missed),
        unresolved_missed=sum(any(covers(r["rect"],valid[k]) and r["state"]!="recovered"
                                  for r in regions) for k in missed),
        motion_gains=sum(hits[k]["source"] in {r["roi_id"] for r in regions
                         if r["reason"]=="motion_without_detection"} for k in gained))
    assert stats["candidates"] == sum(stats[k] for k in (
        "processed","request_skips","byte_skips","deadline_skips","expired","errors"))
    for size in ("small","medium","large"):
        stats[size] = sum(size_bin(v)==size for v in valid.values())
        stats[size+"_tp"] = sum(size_bin(valid[k])==size for k in hits)
    return stats,ranks


def aggregate(g, ranks):
    s = g.sum(numeric_only=True)
    a = [ap([v for i in g.index for v in ranks[i][level]],int(s["gt"])) for level in LEVELS]
    result = dict(n=len(g),**scores(int(s.tp),int(s.fp),int(s["gt"])),ap50=a[0],ap5095=np.mean(a),
        recovery_recall=ratio(s.gains,s.missed),
        recovery_precision=ratio(s.gains,s.new_correct+s.new_false),
        extra_per_gain=ratio(s.extra,s.gains),completion=ratio(s.processed,s.candidates),
        unresolved_rate=ratio(s.unresolved,s.candidates),coverage=ratio(s.covered,s.missed),
        mae=ratio(s.abs_error,s.estimates),bias=ratio(s.residual,s.estimates))
    for col in ("total","extra","client_ms","server_ms","attempt_ms","processing_ms","wait_ms",
                "http_ms","motion_ms","inference_ms","area","offered","offered_jpeg"):
        values = g[col].dropna()
        result.update({col+"_mean":values.mean(),col+"_p50":values.median(),
                       col+"_p95":values.quantile(.95),col+"_sd":values.std()})
    for col in ("small","medium","large"):
        result[col+"_recall"] = ratio(s[col+"_tp"],s[col])
    for key in s.index:
        if key not in result and key not in ("frame","client_ms","attempt_ms","server_ms"):
            result[key] = s[key]
    for col in ("timely","server_timely","timeout","failed"):
        result[col+"_rate"] = s[col]/len(g)
    return result


def main():
    OUT.mkdir(exist_ok=True)
    inventory().to_csv(OUT/"inventory.csv",index=False)
    stats,ranks = zip(*(summarize_frame(row) for row in result_files(Path("runs/held"))))
    df = pd.DataFrame(stats)
    counts = df.groupby(KEY)["mode"].nunique()
    assert len(counts)==240 and counts.eq(7).all() and len(df)==1680
    base = df[df["mode"]=="B1"].set_index(KEY).total
    df["extra"] = df.total-base.reindex(pd.MultiIndex.from_frame(df[KEY])).values
    df.to_csv(OUT/"frames.csv",index=False)
    for fields in (["mode"],["profile","mode"],["seq","mode"],["seq","profile","mode"]):
        rows = [dict(zip(fields,key),**aggregate(g,ranks)) for key,g in df.groupby(fields)]
        pd.DataFrame(rows).to_csv(OUT/("-".join(fields)+".csv"),index=False)
    pairs = []
    for mode in ("B0","B1","B2","A1","A2","A3"):
        for field in ("total","timely","attempt_ms","client_ms","tp","gains","fp"):
            pivot = df.pivot(index=KEY,columns="mode",values=field)[["P",mode]].dropna()
            delta = pivot.P-pivot[mode]
            pairs.append(dict(comparator=mode,metric=field,n=len(delta),mean=delta.mean(),
                        median=delta.median(),sd=delta.std(),p95=delta.quantile(.95),
                        percent=ratio(100*delta.sum(),pivot[mode].sum())))
    pd.DataFrame(pairs).to_csv(OUT/"paired.csv",index=False)


if __name__ == "__main__":
    main()
