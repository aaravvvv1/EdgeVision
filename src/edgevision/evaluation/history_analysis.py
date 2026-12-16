"""Retrospective client horizon, exact key alignment and reliability summaries."""
import json
import pandas as pd

from .analysis import OUT, summarize_frame
from .metrics import match, truth
from .reliability import FOLDER


def historical(data):
    horizon = data["horizon_ns"]
    polls = data["polls"]
    frames = []
    for row in data["live"]:
        t = row["report"]
        f = t["frame"]
        key = ("camera_id","frame_id","admitted_ns")
        revisions = [p for p in polls if "revision" in p and
                     all(p[k]==f[k] for k in key) and p["receipt_ns"]<=horizon]
        hist = data["histories"].get(str(f["frame_id"]),{})
        archive = hist.get("revisions",[])
        for rev in revisions:
            assert rev["detections"] == archive[rev["revision"]-1]["detections"]
        valid,ignore,_ = truth(row["seq"],row["frame"])
        # At the horizon a late-but-delivered live result may be available for
        # retrospective review. It never enters the deadline-constrained metric.
        baseline = t.get("delivered",[])
        initial,false,_,_ = match(baseline,valid,ignore)
        final = revisions[-1]["detections"] if revisions else baseline
        hits,fp,_,_ = match(final,valid,ignore)
        sources = {p["roi_id"] for p in revisions if p["status"] in ("recovered","inconclusive")}
        gains = [k for k in hits.keys()-initial.keys() if hits[k]["source"] in sources]
        stats,_ = summarize_frame(row)
        generated = len(archive)+len(hist.get("pending",[]))
        known = [r for r in archive if r["updated_ns"]<=horizon]
        frames.append(dict(seq=row["seq"],enabled=int(data["enabled"]),frame=row["frame"],
            gt=len(valid),tp=len(hits),fp=len(fp),baseline_tp=len(initial),baseline_fp=len(false),
            live_tp=stats["tp"],live_fp=stats["fp"],live_bytes=stats["total"],
            timely=stats["timely"],attempt_ms=stats["attempt_ms"],client_ms=stats["client_ms"],
            generated=generated,completed=len(revisions),inspected=len(sources),
            retained_lost=len(initial.keys()-hits.keys()),gains=len(gains),
            new_fp=sum(b["source"] in sources for b in fp),
            expired_jobs=sum(p["status"]=="expired" for p in known),
            queue_full=sum(p["detail"]=="queue capacity" for p in known),
            missing=int(any(p["detail"] in ("original missing","original expired") for p in known)),
            pending=generated-len(known),age_s=(horizon-f["admitted_ns"])/1e9))
    return frames


def main():
    OUT.mkdir(exist_ok=True)
    hist,events = [],[]
    for path in sorted(FOLDER.glob("MOT*.json")):
        data = json.loads(path.read_text())
        hist.extend(historical(data))
        for p in data["polls"]:
            complete = "revision" in p
            events.append(dict(seq=data["seq"],status=p["status"],bytes=p["bytes"],
                  poll_bytes=sum(e.get("up",0)+e.get("down",0) for e in p["events"]
                                 if e["path"]=="/deferred/poll"),
                  pending=p.get("pending"),grant=int("roi_id" in p),
                  delay_ms=(p["receipt_ns"]-p["admitted_ns"])/1e6 if complete else None,
                  in_time=int(p["receipt_ns"]<=data["horizon_ns"]),
                  cache=p.get("cache"),overrun=p.get("overrun",0)))
    h = pd.DataFrame(hist)
    e = pd.DataFrame(events)
    h.to_csv(OUT/"history.csv",index=False)
    e.to_csv(OUT/"polls.csv",index=False)
    print(h.groupby("enabled").sum(numeric_only=True).T.to_string())
    print(h.groupby("enabled")[["attempt_ms","client_ms"]].median())
    print(e.groupby("status").size(),e[["bytes","poll_bytes","grant","overrun"]].sum(),
          e.delay_ms.describe(),e.pending.max())
    for name in ("stress","maps"):
        raw = json.loads((FOLDER/f"{name}.json").read_text())
        rows = []
        for r in raw:
            t = r["report"]
            probe = r.get("probe") or {}
            rows.append(dict(timely=int(t["client_timely"]),error=t.get("error"),
                        latency=t["transaction_ns"]/1e6,
                        probe=probe.get("answer",{}).get("status"),
                        mapping=r.get("mapping"),wall=r.get("wall_ms"),
                        start_ns=r.get("start_ns"),bytes=t["total"],**r.get("resources",{})))
        df = pd.DataFrame(rows)
        df.to_csv(OUT/(name+".csv"),index=False)
        if name=="stress":
            print("stress seconds",(df.start_ns.iloc[-1]-df.start_ns.iloc[0])/1e9+df.latency.iloc[-1]/1000)
            print(df.probe.value_counts(),df.error.value_counts(),df.timely.sum())
            print(df.select_dtypes("number").agg(["min","max","median"]).T)
        else:
            print(df.groupby("mapping")[["timely","latency","wall","bytes"]].mean())


if __name__ == "__main__":
    main()
