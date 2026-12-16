"""Local publication figures. Undefined rates remain gaps."""
from pathlib import Path
import json
import os

os.environ.setdefault("MPLCONFIGDIR", str(Path("runs/matplotlib").resolve()))
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from .analysis import OUT
from .metrics import truth, match, live
from .runner import image, MATRIX, VARIANTS

DEST = Path("runs/figures")
ORDER = list(VARIANTS)
COLORS = ["#596579","#28849B","#8A62B0","#C64E19","#56811E","#164481","#AE386D"]
plt.rcParams.update({"font.size":10,"font.family":"DejaVu Sans","axes.spines.top":False,
                     "axes.spines.right":False,"axes.edgecolor":"#CBD4DD","axes.axisbelow":True,
                     "text.color":"#162F44","axes.labelcolor":"#243954","svg.fonttype":"none",
                     "axes.titleweight":"bold","axes.titlelocation":"left"})


def chart(title,sub="240 scheduled frames per method  /  4 held-out videos",width=8):
    fig,ax = plt.subplots(figsize=(width,4.8))
    fig.subplots_adjust(top=.78,bottom=.19,left=.12,right=.97)
    fig.text(.06,.91,title,fontsize=16,weight="bold")
    fig.text(.06,.84,sub,color="#47627B")
    ax.grid(axis="y",color="#E4EAF1")
    return ax


def save(name):
    for ext in ("png","svg"):
        plt.savefig(DEST/f"{name}.{ext}",dpi=220,bbox_inches="tight",pad_inches=.22)
    plt.close()


def bars(data,cols,labels,unit,title,name):
    ax = chart(title)
    for i,col in enumerate(cols):
        x = np.arange(len(data))+(i-(len(cols)-1)/2)*.37
        bar = ax.bar(x,data[col],width=.35 if len(cols)>1 else .64,
                     color=["#256885","#DD723C"][i] if len(cols)>1 else COLORS,label=labels[i])
        ax.bar_label(bar,fmt="%.2f" if data[col].max()<=1 else "%.0f",fontsize=8,padding=3)
    ax.set_xticks(np.arange(len(data)),data.index)
    ax.set_ylabel(unit)
    ax.margins(y=.2)
    if len(cols)>1:
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.1),ncol=2,frameon=False)
    save(name)


def main():
    DEST.mkdir(exist_ok=True)
    d = pd.read_csv(OUT/"mode.csv").set_index("mode").loc[ORDER]
    p = pd.read_csv(OUT/"profile-mode.csv")
    bars(d,["total_mean"],["Total"],"Application bytes per scheduled frame",
         "Live communication including blocked attempts","01-bytes")
    bars(d,["precision","recall"],["Precision","Recall"],"Pedestrian score",
         "Timely detection at IoU 0.50","02-detection")
    bars(d,["ap50","ap5095"],["AP50","AP50–95"],"Average precision",
         "Ranked pedestrian detections at the operating cutoff","03-ap")
    for metric,title,unit,name in [
        ("client_ms_p50","Median latency among delivered decisions","Client latency (ms)","04-latency"),
        ("timely_rate","Timely delivery across four link profiles","Fraction of scheduled frames","05-deadlines")]:
        ax = chart(title,"60 frames per method and profile  /  gaps indicate no delivery",10)
        for i,mode in enumerate(ORDER):
            y = p[p["mode"]==mode].set_index("profile").loc[MATRIX,metric]
            ax.plot(np.arange(4)+(i-3)*.031,y,marker="o",color=COLORS[i],lw=1.3,label=mode)
        ax.set_xticks(range(4),["0.5 / 150 / 300","1 / 80 / 600","2 / 20 / 600","5 / 20 / 1000"])
        ax.set_xlabel("Uplink (Mbps)  /  RTT (ms)  /  deadline (ms)")
        ax.set_ylabel(unit)
        ax.legend(ncol=7,loc="upper center",bbox_to_anchor=(.5,-.2),frameon=False)
        save(name)
    bars(d,["gains"],["Gained"],"New GT matches","Previously missed pedestrians matched after recovery","06-gains")
    ax = chart("Timely detection quality and communication cost")
    for i,mode in enumerate(ORDER):
        x,y = d.loc[mode,["total_mean","f1"]]
        ax.scatter(x/1000,y,s=70,color=COLORS[i])
        offset = [(5,0),(-22,-8),(-30,6),(5,-12),(0,-17),(8,5),(-23,11)][i]
        ax.annotate(mode,(x/1000,y),xytext=offset,textcoords="offset points",weight="bold")
    ax.set_xlabel("Mean live application kB per scheduled frame")
    ax.set_ylabel("F1 at IoU 0.50")
    ax.margins(y=.15,x=.10)
    save("07-quality-cost")
    ax = chart("What happened to each candidate?",width=10)
    bottom = np.zeros(7)
    for col,label,color in zip(["recovered","inconclusive","request_skips","byte_skips","deadline_skips","expired","errors"],
             ["Recovered","Inconclusive","Count cap","Byte cap","Time","Expired","Error"],COLORS):
        ax.bar(ORDER,d[col],bottom=bottom,label=label,color=color)
        bottom += d[col].values
    ax.set_ylabel("Candidate count")
    ax.legend(ncol=4,loc="upper center",bbox_to_anchor=(.5,-.1),frameon=False)
    save("08-inspection")
    ax = chart("Unresolved regions depend on the proposal set","240 frames per method  /  labels show total proposals  /  — undefined")
    ax.bar(ORDER,d.unresolved_rate,color=COLORS)
    for i,count in enumerate(d.candidates):
        ax.text(i,.03 if not count else d.unresolved_rate.iloc[i]+.025,
                f"{int(count)}" if count else "—",ha="center")
    ax.set_ylim(0,1.12)
    ax.set_ylabel("Unresolved fraction")
    save("09-unresolved")
    s = pd.read_csv(OUT/"seq-mode.csv")
    ax = chart("FIFO recovered more misses in each sequence","60 frames per method and video  /  same proposal logic and caps")
    for j,m in enumerate(["P","A2"]):
        v = s[s["mode"]==m]
        ax.bar(np.arange(4)+(j-.5)*.35,v.gains,width=.34,color=COLORS[3+j*2],
               label=["P  ·  adaptive","A2  ·  FIFO"][j])
    ax.set_xticks(range(4),v.seq.str[:8])
    ax.set_ylabel("New GT matches")
    ax.legend(frameon=False,loc="upper center")
    save("10-scheduling")
    history()
    examples()


def history():
    h = pd.read_csv(OUT/"history.csv")
    events = pd.read_csv(OUT/"polls.csv")
    a = h[h.enabled==1].groupby("seq").sum(numeric_only=True)
    e = events.groupby("seq").sum(numeric_only=True)
    for name,title,fields,labels,unit,frame in [
        ("11-history","Inspections and genuine historical gains",["inspected","gains"],
         ["Processed","New GT matches"],"Count",a),
        ("12-overhead","Deferred communication and polling cost",["bytes","poll_bytes"],
         ["All deferred","Poll subset"],"Application bytes",e),
        ("13-live","Live attempt latency with historical queuing",[0,1],
         ["Disabled","Enabled"],"Median attempt (ms)",h.pivot_table(index="seq",columns="enabled",values="attempt_ms",aggfunc="median")),
        ("14-retention","Cache hits and unavailable originals",["hit","lost"],
         ["Available","Missing or expired"],"Distinct requested frames",
         retention())]:
        ax = chart(title,"12 frame burst per video and arm  /  10 s retrospective horizon")
        for j,col in enumerate(fields):
            bar = ax.bar(np.arange(4)+(j-.5)*.36,frame[col],width=.34,color=COLORS[3+j*2],label=labels[j])
            ax.bar_label(bar,fmt="%.0f",fontsize=9,padding=3)
        ax.set_xticks(range(4),frame.index.str[:8])
        ax.set_ylabel(unit)
        ax.margins(y=.18)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.1),ncol=2,frameon=False)
        save(name)


def retention():
    rows = []
    for file in sorted(Path("runs/reliability").glob("MOT*-1.json")):
        data = json.loads(file.read_text())
        groups = {p["frame_id"]:p["cache"] for p in data["polls"] if "cache" in p}
        lost = sum(s in ("missing","expired") for s in groups.values())
        rows.append(dict(seq=data["seq"],hit=len(groups)-lost,lost=lost))
    return pd.DataFrame(rows).set_index("seq")


def examples():
    df = pd.read_csv(OUT/"frames.csv")
    p = df[df["mode"]=="P"]
    fig,axes = plt.subplots(1,2,figsize=(12,5))
    for ax,subset,success in zip(axes,[p[p.gains>0],p[p.new_false>0]],[True,False]):
        row = subset.iloc[0]
        rows = [r for f in Path("runs/held").glob(row.seq+"-*-P.json")
                for r in json.loads(f.read_text()) if r["frame"]==row.frame]
        t = rows[0]["report"]
        gt,ignore,_ = truth(row.seq,row.frame)
        hits,false,_,_ = match(live(t),gt,ignore)
        prior = match([b for b in t["result"]["initial"] if b["confidence"]>=.5],gt,ignore)[0]
        box = (hits[min(hits.keys()-prior.keys())] if success else
               next(b for b in false if b["source"].startswith("r")))
        ax.imshow(image(row.seq,row.frame)[:,:,::-1])
        x,y,r,b = box["rect"]
        w = max(r-x,b-y,70)
        for rect in gt.values():
            l,u,a,v = rect
            ax.add_patch(Rectangle((l,u),a-l,v-u,fill=False,edgecolor="#45FFDA",lw=1.4))
        ax.add_patch(Rectangle((x,y),r-x,b-y,fill=False,edgecolor="#FFAE23",lw=2.5,linestyle="--"))
        ax.set_xlim((x+r)/2-w,(x+r)/2+w)
        ax.set_ylim((y+b)/2+w,(y+b)/2-w)
        ax.set_axis_off()
        ax.set_title(("New match" if success else "False positive")+f"   /   {row.seq[:8]}   ·   frame {row.frame}")
    fig.text(.12,.025,"P   /   First qualifying examples   ·   Teal = pedestrian GT   ·   Dashed amber = prediction   ·   MOTChallenge, CC BY-NC-SA 3.0")
    save("15-cases")


if __name__ == "__main__":
    main()
