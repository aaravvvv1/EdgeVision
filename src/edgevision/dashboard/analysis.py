"""Camera transactions shared by image and video workspaces. No detector runs here."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import csv
import json
from time import perf_counter

from PIL import Image, ImageDraw
import cv2

from edgevision.camera.camera import Client
from edgevision.camera.encoding import jpeg
from edgevision.camera.visual import font
from . import session

COMPARE = ("B0","B1","B2","P")


@dataclass
class Sample:
    report: dict
    media: dict[str,bytes]


def shrink(image, side=960):
    h,w = image.shape[:2]
    scale = min(1.,side/max(w,h))
    if scale < 1:
        image = cv2.resize(image,(max(1,round(w*scale)),max(1,round(h*scale))),
                           interpolation=cv2.INTER_AREA)
    return jpeg(image,90)


def capture(client, pixels, options, mode, stamp=0, video=False, original=None):
    options.apply(client)
    report,media = client.run(pixels,mode,stamp,options.side,options.quality)
    report["source_pixels_sha256"] = sha256(memoryview(pixels)).hexdigest()
    client.cache.purge()
    report["camera"] = dict(original_bytes=client.cache.used,
        retained_bytes=client.history.store.used, originals=len(client.cache.entries),
        storage=client.history.mode or "legacy", history_limit=client.history.budget.limit,
        stride=options.stride if video else None)
    report["synthetic"] = client.info["detector"]["model"]=="scripted"
    for key,(_,_,roi) in client.history.store.items.items():
        if key[2]==report["frame"]["admitted_ns"]:
            media["retained_"+key[-1]] = shrink(roi,320)
    if original is not None:
        media["original"] = original
    elif video:
        media["original"] = shrink(pixels)
    else:
        media["original"] = cv2.imencode(".png",pixels)[1].tobytes()
    return Sample(report, media)


def analyze(pixels, options, compare=False, port=None, progress=None):
    records = []
    client = Client(port or session.PORT,deliver=True,trace=True)
    try:
        modes = COMPARE if compare else (options.mode,)
        for i, mode in enumerate(modes):
            if progress:
                progress(i/len(modes),text=f"Sending {mode} · {i+1} of {len(modes)}")
            original = records[0].media["original"] if records else None
            sample = capture(client,pixels,options,mode,original=original)
            records.append(sample)
    finally:
        client.http.close()
    return records


def measure(t):
    frame = t["frame"]
    result = t.get("result",{})
    events = [e for e in t["events"] if e["path"] in ("/frames","/crops")]
    inspected = result.get("inspection",{})
    def total(field):
        return sum(e.get(field,0) for e in events)
    return dict(mode=frame["variant"], frame=frame["frame_id"], source_ms=frame["source_timestamp_ms"],
                bytes=t["total"], upload_B=t["uplink"], download_B=t["downlink"],
                offered_JPEG_B=total("jpeg"), sent_JPEG_B=sum(e["jpeg"] for e in events if e.get("up")),
                objects=len(result.get("detections",[])) if result.get("complete") else None,
                scores=" | ".join(f'{b["confidence"]:.3f}' for b in result.get("detections",[])),
                requests=len(result.get("requests",[])), inspected=inspected.get("inspected"),
                unresolved=inspected.get("unresolved"), recovered=inspected.get("states",{}).get("recovered",0),
                processing_ms=round(total("server_ns")/1e6,2), http_ms=round(total("http_ns")/1e6,2),
                emulated_ms=round(total("up_wait_ms")+total("down_wait_ms"),2),
                duration_ms=round(t["transaction_ns"]/1e6,2), timely=t["client_timely"],
                error=t.get("error") or t.get("inspection_error",""))


def comparison(samples):
    rows = [measure(s.report) for s in samples]
    base = next((r for r in rows if r["mode"]=="B0"),None)
    def conditions(t):
        return (t.get("source_pixels_sha256"), t["config"]["detector"].get("sha256"),
                t["frame"]["policy"], t["encoding"])
    reference = next((s.report for s in samples if s.report["frame"]["variant"]=="B0"),None)
    for row,sample in zip(rows,samples):
        valid = (base and base["timely"] and base["bytes"] and row["timely"]
                 and reference.get("source_pixels_sha256")
                 and conditions(reference)==conditions(sample.report))
        row["fewer_B_vs_B0_pct"] = round(100*(1-row["bytes"]/base["bytes"]),2) if valid else None
    return rows


def csv_bytes(rows):
    import io
    text = io.StringIO(newline="")
    if rows:
        writer = csv.DictWriter(text,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return text.getvalue().encode("utf-8-sig")


def png(image):
    buf = BytesIO()
    image.save(buf,format="PNG")
    return buf.getvalue()


def draw(sample, layer="final", selected=None, boxes=None):
    """Fit native half-open rectangles onto a review image, suppress colliding labels."""
    t = sample.report
    res = t.get("result",{})
    im = Image.open(BytesIO(sample.media["original"])).convert("RGB")
    im.thumbnail((1440,1080))
    w,h = t["frame"]["original_size"]
    d = ImageDraw.Draw(im)
    taken = []
    if boxes is None:
        boxes = res.get("initial" if layer=="initial" else "detections",[])
    if layer=="requests":
        ids = {r["roi_id"] for r in res.get("requests",[])}
        boxes = [r for r in res.get("regions",[]) if r["roi_id"] in ids]
    if selected:
        boxes = [selected]
    size = max(12,min(23,im.width//48))
    face = font(size,True)
    for b in boxes:
        rect = [round(n*(im.height/h if j%2 else im.width/w)) for j,n in enumerate(b["rect"])]
        color = "#135cd0" if "roi_id" in b or b.get("source","").startswith("r") else "#007966"
        if selected:
            # Keep the requested pixels clear, dim only the surrounding context.
            patch = im.crop(rect)
            im.paste(Image.blend(im,Image.new("RGB",im.size,"#092844"),.45))
            im.paste(patch,rect[:2])
            border = max(3,round(im.width*.013))
            d.rectangle(rect,outline="#ffffff",width=border+3)
            d.rectangle(rect,outline="#0075ff",width=border)
        else:
            d.rectangle(rect,outline=color,width=max(2,size//6))
        label = b.get("roi_id") or f'{b["label"]} {b["confidence"]:.0%}'
        width = int(d.textlength(label,font=face))+10
        x = max(0,min(im.width-width,rect[0]))
        y = max(0,rect[1]-size-7)
        if any(x < r and x+width > l and abs(y-top)<size+7 for l,r,top in taken):
            continue
        taken.append((x,x+width,y))
        d.rectangle((x,y,x+width,y+size+6),fill=color)
        d.text((x+4,y),label,fill="white",font=face)
    if layer=="final" and not t.get("client_timely") and boxes is not None:
        d.rectangle((0,0,im.width,size+10),fill="#8f292c")
        d.text((3,0),"No timely live delivery",font=face,fill="white")
    return im


def montage(samples):
    page = Image.new("RGB",(1280,920),"#edf4f8")
    d = ImageDraw.Draw(page)
    for i,s in enumerate(samples):
        row = measure(s.report)
        x,y = 640*(i%2),460*(i//2)
        im = draw(s)
        im.thumbnail((620,395))
        page.paste(im,(x+(640-im.width)//2,y+50))
        d.text((x+14,y+8),f'{row["mode"]}     {row["bytes"]:,} B     {row["duration_ms"]} ms'
               + ("   On time" if row["timely"] else "   Undelivered"),font=font(22,True),fill="#103650")
    return png(page)
