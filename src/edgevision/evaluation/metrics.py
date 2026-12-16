"""Single-class detection, independent of inference. Explicit operating-point AP."""
import csv
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from ..common.geometry import iou


def ratio(n,d):
    return n/d if d else None


@lru_cache(maxsize=6)
def annotations(seq):
    labels = defaultdict(list)
    with (Path("data/raw/mot17")/seq/"gt/gt.txt").open() as f:
        for row in csv.reader(f):
            n, track, x,y,w,h,mark,cls,vis = map(float,row[:9])
            if cls not in {1,2,7,8,12}:
                continue
            labels[int(n)].append((int(track),(x-1,y-1,x+w-1,y+h-1),
                                   cls != 1 or mark != 1,vis))
    return labels


def truth(seq, n):
    size = (640,480) if seq.startswith("MOT17-05-") else (1920,1080)
    valid, ignore, visibility = {}, [], {}
    for key,(x,y,r,b),skip,vis in annotations(seq)[n]:
        box = max(0,x),max(0,y),min(size[0],r),min(size[1],b)
        if box[0]>=box[2] or box[1]>=box[3]:
            continue
        if skip:
            ignore.append(box)
        else:
            if key in valid:
                raise ValueError("duplicate annotation")
            valid[key] = box
            visibility[key] = vis
    return valid,ignore,visibility


def match(boxes, valid, ignore, threshold=.5):
    hits, false, duplicate, ranked = {}, [], 0, []
    for box in sorted(boxes,key=lambda b:-b["confidence"]):
        if box["class_id"] != 0:
            continue
        overlaps = [(iou(box["rect"],rect),k) for k,rect in valid.items()]
        best,key = max(((v,k) for v,k in overlaps if k not in hits),default=(0,None))
        if best >= threshold:
            hits[key] = box
            ranked.append((box["confidence"],1))
        else:
            dup = any(v >= threshold for v,_ in overlaps)
            if not dup and any(iou(box["rect"],rect) >= threshold for rect in ignore):
                continue
            duplicate += int(dup)
            false.append(box)
            ranked.append((box["confidence"],0))
    return hits,false,duplicate,ranked


def ap(ranked, total):
    """101 recall samples from a monotone precision envelope. Stable tie order."""
    if not total:
        return None
    if not ranked:
        return 0.
    flags = [hit for _,hit in sorted(ranked,key=lambda x:-x[0])]
    hits = np.cumsum(flags)
    envelope = np.maximum.accumulate((hits/np.arange(1,len(flags)+1))[::-1])[::-1]
    first = np.searchsorted(hits*100,np.arange(101)*total)
    return float(np.append(envelope,0)[first].mean())


def scores(tp,fp,gt):
    return dict(tp=tp,fp=fp,fn=gt-tp,precision=ratio(tp,tp+fp),
                recall=ratio(tp,gt),f1=ratio(2*tp,tp+fp+gt))


def result_files(folder):
    snapshot = json.loads((folder/"snapshot.json").read_text())
    for s,b,p,m,frames in snapshot["order"]:
        rows = json.loads((folder/f"{s}-{b}-{m}.json").read_text())
        if [(r["seq"],r["frame"],r["profile"],r["mode"]) for r in rows] != [
                (s,n,p,m) for n in frames]:
            raise ValueError("incomplete or mismatched block")
        yield from rows


def live(report):
    return report["delivered"] if report.get("client_timely") else []


def calibration(folder):
    gt = tp = fp = size = count = 0
    errors, times = [], []
    for row in result_files(folder):
        report = row["report"]
        valid,ignored,_ = truth(row["seq"],row["frame"])
        hits,false,_,_ = match(live(report),valid,ignored)
        gt += len(valid)
        tp += len(hits)
        fp += len(false)
        size += report["total"]
        count += 1
        result = report.get("result",{})
        estimates = {r["roi_id"]:r["estimated_jpeg"] for r in result.get("regions",[])}
        for event in report["events"]:
            if event.get("roi_id") and event["jpeg"] and event.get("up"):
                errors.append(event["jpeg"]-estimates[event["roi_id"]])
                times.append(event["server_ns"]/1e6)
    print(folder, count, scores(tp,fp,gt), size/count, "bytes/frame",len(errors),
          "crop errors mean",np.mean(errors), "server median",np.median(times))


if __name__ == "__main__":
    for name in ("default","alternative"):
        calibration(Path("runs/cal-"+name))
