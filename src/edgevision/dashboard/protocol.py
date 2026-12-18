"""Read-only projection of recorded exchanges. Never infer packets from link settings."""
from collections import Counter
from PIL import Image, ImageDraw

from edgevision.camera.visual import font
from .analysis import png

ENDPOINTS = {
    "/frames": ("POST","Send camera JPEG and optional motion grid","Return region requests"),
    "/crops": ("POST","Send crop or failure notice","Return receipt"),
    "/results": ("GET","Check live decision","Return live snapshot"),
    "/deferred/retain": ("POST","Ask what to retain","Return retention instructions"),
    "/deferred/availability": ("POST","Confirm available pixels","Return queue acknowledgement"),
    "/deferred/poll": ("POST","Poll while idle","Return lease or queue status"),
    "/deferred/crops": ("POST","Send historical crop or failure","Return historical outcome"),
    "/history": ("GET","Check historical record","Return revisions and availability"),
}


def route(path):
    return next(k for k in ENDPOINTS if path==k or path.startswith(k+"/"))


def same_frame(frame, poll):
    return all(poll.get(k)==frame[k] for k in ("camera_id","frame_id","admitted_ns"))


def exchanges(t,polls=(),diagnostics=()):
    """Attach grants to the exact frame only. Empty polls belong to the session."""
    f = t["frame"]
    entries = list(t["events"])+t.get("retention",{}).get("events",[])+list(diagnostics)
    for p in polls:
        if same_frame(f,p):
            entries.extend(p["events"])
    return sorted(entries,key=lambda e:e.get("before_upload_ns",e.get("dispatch_ns",0)))


def messages(t,polls=(),diagnostics=()):
    frame = t["frame"]
    output = []
    for event in exchanges(t,polls,diagnostics):
        path = event["path"]
        key = route(path)
        method,ask,reply = ENDPOINTS[key]
        code = event.get("status")
        request = event.get("request",{})
        if key=="/frames":
            ask = "Send full JPEG" if frame["variant"]=="B0" else "Send preview"
            if request.get("motion_grid") is not None:
                ask += " + motion grid"
        if key in ("/crops","/deferred/crops"):
            ask = ("Send historical crop" if key.startswith("/deferred") else "Send crop") if event.get("jpeg") else "Report unavailable crop"
        outcome = str(code or ("Blocked" if event.get("blocked") else "Unconfirmed"))
        if code and code>=400:
            reply = "HTTP rejection"
        elif event.get("decision_bytes"):
            reply += " + live decision"
        if key.startswith("/deferred") and isinstance(event.get("reply"),dict):
            outcome = event["reply"].get("status",outcome)
        elif key=="/crops" and code==200 and event.get("reply"):
            outcome = event["reply"][0].get("status",outcome)
        reason = ""
        if not code or code>=400 or event.get("blocked"):
            reason = ("Link allowance exceeded" if event.get("blocked") else
                      "Expired" if code==410 else f"HTTP {code}" if code else "No confirmed response")
        for leg in (["up","down"] if code else ["up"]):
            up = leg=="up"
            at = event.get("dispatch_ns",event.get("before_upload_ns"))
            if at is not None and not up:
                at = event.get("received_ns",at+event["http_ns"])
            payload = event.get("jpeg",0) if up else 0
            meta = event.get("metadata",0) if up else event["down"]
            offered = event.get("attempted_bytes",0) if up else event["down"]
            output.append(dict(
                at_ms=round((at-frame["admitted_ns"])/1e6,3) if at is not None else None,
                sender="Camera" if up else "Server", receiver="Server" if up else "Camera",
                message=(ask if up else reply) if code else "Attempt · "+ask,
                method=method, endpoint=path, status=code,frame=frame["frame_id"],
                region=request.get("roi_id",event.get("roi_id","")),body_B=event.get(leg),
                offered_B=offered,jpeg_B=payload,metadata_B=meta,
                framing_B=max(0,offered-meta-payload) if up else 0,
                http_ms=round(event["http_ns"]/1e6,3) if not up else None,
                processing_ms=round(event["server_ns"]/1e6,3) if not up and "server_ns" in event else None,
                serialization_ms=event.get(leg+"_transfer_ms"),propagation_ms=event.get(leg+"_propagation_ms"),
                actual_wait_ms=event.get(leg+"_wait_ms"),outcome=outcome,reason=reason,
                scope="diagnostic" if method=="GET" else "historical" if key.startswith("/deferred") else "live",
                metadata=request if up else event.get("reply",t.get("result") if key=="/results" and code==200 else None)))
    return output


def flat(rows):
    return [{k:v for k,v in row.items() if k!="metadata"} for row in rows]


def totals(rows):
    costs = Counter()
    for r in rows:
        costs[r["scope"]+"_B"] += r["body_B"] or 0
        if r["scope"]!="diagnostic":
            costs["upload_B" if r["sender"]=="Camera" else "download_B"] += r["body_B"] or 0
    return {k:costs[k] for k in ["live_B","historical_B","diagnostic_B","upload_B","download_B"]}


def stages(t,polls=()):
    res = t.get("result",{})
    steps = ["Camera captured the original and prepared a JPEG."]
    f = t["frame"]
    if f["motion_grid"] is not None:
        steps.append("Camera computed motion from two samples.")
    if "initial_detection_ns" in res.get("timings_ns",{}):
        steps.append(f'Server ran detection and proposed {len(res["regions"])} candidate regions.')
    for r in res.get("regions",[]):
        details = r.get("detail") or r["state"].replace("_"," ")
        steps.append(f'{r["roi_id"]} · {r.get("selection","No grant")} · {details}')
    if any(e.get("jpeg") and e["path"]=="/crops" for e in t["events"]):
        steps.append("Camera retrieved the exact original and encoded the selected pixels.")
    if res.get("crops"):
        steps.append(f'Server ran inference on {len(res["crops"])} crops and fused the predictions.')
    if res.get("complete"):
        steps.append(f'Live decision closed · {res["inspection"]["unresolved"]} unresolved.')
    if "delivered" in t:
        steps.append("Decision received · "+("on time" if t["client_timely"] else "timeliness not confirmed"))
    if t.get("error"):
        steps.append(t["error"])
    log = t.get("retention",{})
    if log.get("plan"):
        steps.append(f'Server offered {len(log["plan"]["regions"])} regions. Camera confirmed {len(log["available"])} available locally.')
    for p in polls:
        if same_frame(f,p) and "revision" in p:
            steps.append(f'Historical revision {p["revision"]} · {p["status"]}')
    return steps


def diagram(rows):
    im = Image.new("RGB",(1180,110+40*len(rows)),"#eef5f7")
    d = ImageDraw.Draw(im)
    d.text((30,18),"EdgeVision    /    Recorded HTTP messages",font=font(27,True),fill="#103451")
    for i,r in enumerate(rows):
        line = f'{r["at_ms"]} ms    {r["sender"]} → {r["receiver"]}    {r["method"]} {route(r["endpoint"])}    {r["message"]}    {r["body_B"]} B    {r["outcome"]}'
        d.text((32,72+40*i),line,font=font(17),fill="#006859" if r["sender"]=="Camera" else "#104573")
    return png(im)
