"""Audit collection completeness, calculate paired outcomes and render Phase 5 only."""
import os

import pandas as pd

from ..evaluation.history_analysis import historical
from ..evaluation.analysis import summarize_frame
from .trials import ROOT, read, order

OUT = ROOT/"derived"


def rows():
    for seq,start,arm,rep in order(False):
        path = ROOT/"independent"/f"block-{seq}-{start}-{arm}-{rep}.json"
        data = read(path)
        assert len(data["live"])==12
        old = historical(data)
        for i,(row,history) in enumerate(zip(data["live"],old,strict=True)):
            assert row["frame"]==start+i+1 and row["seq"]==seq
            live,_ = summarize_frame(row)
            t = row["report"]
            retain = t.get("retention",{})
            resources = row["resources"]
            offered = len(retain.get("plan",{}).get("regions",[]))
            ack = len(retain.get("available",[]))
            queued = len(retain.get("queued",[]))
            eligible = live["byte_skips"]+live["request_skips"]+live["deadline_skips"]+live["expired"]
            yield dict(context=start,arm=arm,rep=rep,**history,live_gains=live["gains"],
                       requests=live["requests"],blocked=live["blocked"],eligible=eligible,
                       offer=offered,available=ack,queued=queued,control=retain.get("bytes",0),
                       rejection=history["queue_full"] if arm=="legacy" else ack-queued,
                       control_ms=retain.get("elapsed_ms",0),rss=resources["camera_rss"],
                       server_rss=resources["server_rss"],depth=resources["pending"],
                       pixels=resources["cache_bytes"]+resources["region_bytes"],
                       kept=resources["region_bytes"],admission=t["frame"]["admitted_ns"])


def history_rows():
    for seq,start,arm,rep in order(False):
        if arm not in ("legacy","region","full"):
            continue
        data = read(ROOT/"independent"/f"block-{seq}-{start}-{arm}-{rep}.json")
        control = sum(r["report"].get("retention",{}).get("bytes",0) for r in data["live"])
        assert control+sum(p["bytes"] for p in data["polls"])==data["history_bytes"]<=500000
        for p in data["polls"]:
            body = sum(e.get("up",0)+e.get("down",0) for e in p["events"]
                       if e["path"]=="/deferred/poll")
            yield dict(context=start,rep=rep,arm=arm,status=p["status"],poll=body,
                       exchange=p["bytes"]-body,grants=int("roi_id" in p),
                       hits=int(p.get("cache")=="ok"),missing=int(p.get("cache") in ("missing","expired")),
                       delay=(p["receipt_ns"]-p["admitted_ns"])/1e6 if "revision" in p else None,
                       within=p["receipt_ns"]<=data["horizon_ns"])


def main():
    OUT.mkdir(exist_ok=True)
    f = pd.DataFrame(rows())
    p = pd.DataFrame(history_rows())
    assert len(f)==288 and f.groupby(["rep","frame"]).arm.nunique().eq(6).all()
    f.to_csv(OUT/"frames.csv",index=False)
    p.to_csv(OUT/"polls.csv",index=False)
    for group,name in [(["arm"],"arms"),(["rep","arm"],"repeats"),(["rep","context","arm"],"blocks")]:
        summary = []
        for key,g in f.groupby(group):
            polls = p
            for col,value in zip(group,key):
                polls = polls[polls[col]==value]
            elapsed = g.groupby(["context","rep"]).admission.agg(lambda x:(x.max()-x.min())/1e9)
            sums = g.sum(numeric_only=True)
            stats = {col:int(sums[col]) for col in (
                "gt live_tp live_fp timely live_gains requests eligible offer available queued rejection "
                "generated inspected expired_jobs pending gains new_fp baseline_tp baseline_fp tp fp control").split()}
            stats.update(n=len(g),live_ms=g.attempt_ms.median(),p95=g.attempt_ms.quantile(.95),
                mean_bytes=g.live_bytes.mean(),fps=11/elapsed.mean(),control_ms=g.control_ms.mean(),
                pixels=g.pixels.max(),retained=g.kept.max(),camera_rss=g.rss.max(),
                server_rss=g.server_rss.max(),queue_peak=g.depth.max(),grants=polls.grants.sum(),
                hit=polls.hits.sum(),missing=polls.missing.sum(),poll=polls.poll.sum(),
                exchange=polls.exchange.sum(),history=sums.control+polls.poll.sum()+polls.exchange.sum(),
                delay_ms=polls.loc[polls.status.isin(["inconclusive","recovered"]),"delay"].median())
            stats["f1"] = 2*sums.live_tp/(sums.live_tp+sums.live_fp+sums["gt"])
            summary.append(dict(zip(group,key),**stats))
        table = pd.DataFrame(summary)
        table.to_csv(OUT/f"{name}.csv",index=False)
        if name=="arms":
            print(table.set_index("arm").T.round(3).to_string())
            plot(table.set_index("arm"))
        if name=="repeats":
            print(table[["rep","arm","timely","live_ms","f1","inspected","gains","new_fp","history"]].round(3))


def plot(table):
    os.environ.setdefault("MPLCONFIGDIR",str((ROOT/"mpl").resolve()))
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    cases = [
        ("historical",["legacy","full","region"],["Legacy","Managed frames","Retained regions"],
         [("inspected","Historical inspections","Count"),("gains","New pedestrian matches","Count"),
          ("history","All historical traffic","Bytes"),("pixels","Peak camera cache","Pixel bytes")]),
        ("network",["legacy","adaptive5","fifo1","fifo5"],["P · 1","P · 5","FIFO · 1","FIFO · 5"],
         [("timely","Timely decisions","Count out of 48"),("f1","Live pedestrian F1","Score"),
          ("live_ms","Median live attempt","Milliseconds"),("mean_bytes","Mean live traffic","Bytes per frame")])]
    for name,arms,labels,fields in cases:
        fig,axs = plt.subplots(2,2,figsize=(11,7))
        fig.subplots_adjust(top=.80,wspace=.27,hspace=.49,left=.10,right=.97)
        fig.text(.06,.92,"Historical recovery under equal storage caps" if name=="historical"
                 else "Matched uplink comparison at 1 and 5 Mbps",fontsize=18,weight="bold",color="#132F47")
        fig.text(.06,.86,"MOT17-13  /  24 distinct frames × 2 runs per arm  /  one moving camera  /  Phase 5",
                 color="#426078")
        for ax,(col,title,unit) in zip(axs.flat,fields):
            values = table.loc[arms,col]
            if col in ("history","pixels"):
                values = values/2**(10 if col=="history" else 20)
                unit = "KiB" if col=="history" else "MiB"
            bars = ax.bar(labels,values,color=["#63778D","#286580","#0A8275","#DF8247"][:len(arms)],width=.62)
            ax.spines[["top","right","left"]].set_visible(False)
            ax.set_axisbelow(True)
            ax.grid(axis="y",color="#DEE6EA")
            ax.set_title(title,loc="left",weight="bold",fontsize=12)
            ax.bar_label(bars,fmt="%.3f" if col=="f1" else "%.1f" if col in ("live_ms","pixels","history") else "%.0f",padding=3)
            ax.set_ylabel(unit)
            ax.margins(y=.25)
        for ext in ("png","svg"):
            fig.savefig(OUT/f"{name}.{ext}",dpi=200)
        plt.close(fig)


if __name__=="__main__":
    main()
