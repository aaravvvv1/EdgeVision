"""Validation diagnostics only. No parameter updating."""
import pandas as pd

from .trials import ROOT, read
from ..evaluation.analysis import summarize_frame, covers
from ..evaluation.metrics import truth
from ..server.fusion import area


def review():
    crops,frames = [],[]
    for path in sorted((ROOT/"validation").glob("block*.json")):
        for row in read(path)["live"]:
            t = row["report"]
            res = t.get("result",{})
            gt,_,_ = truth(row["seq"],row["frame"])
            frames.append(summarize_frame(row)[0])
            for r in res.get("regions",[]):
                if "cap" not in r:
                    continue
                x,y,a,b = rect = r["rect"]
                boxes = [v for v in gt.values() if covers(rect,v)]
                partial = any(l<x or u<y or w>a or h>b for l,u,w,h in boxes)
                events = [e for e in t["events"] if e.get("roi_id")==r["roi_id"]]
                e = events[0] if events else {}
                crops.append(dict(mode=row["mode"],seq=row["seq"],frame=row["frame"],
                    roi=r["roi_id"],area=area(rect),motion=int(r["motion"]>0),
                    confidence=1-r["uncertainty"] if r["uncertainty"] else None,
                    no_center=int(not boxes),truncated=int(partial),
                    estimate=r["estimated_jpeg"],jpeg=e.get("jpeg"),
                    processing=res["timings_ns"].get(r["roi_id"]+"_detection_ns",0)/1e6,
                    wait=e.get("up_wait_ms",0)+e.get("down_wait_ms",0)))
    df = pd.DataFrame(crops)
    f = pd.DataFrame(frames)
    folder = ROOT/"derived"
    folder.mkdir(exist_ok=True)
    df.to_csv(folder/"scheduler-crops.csv",index=False)
    f.to_csv(folder/"scheduler-frames.csv",index=False)
    print(f.groupby("mode")[["requests","processed","inconclusive","gains","timely","wait_ms",
                              "total","motion_regions","rejected"]].sum().to_string())
    print(df.groupby("mode")[["area","confidence","estimate","jpeg","processing"]].median())
    print(df.assign(slow=df.processing>40).groupby("mode")[["slow","motion","no_center","truncated"]].sum())


if __name__=="__main__":
    review()
