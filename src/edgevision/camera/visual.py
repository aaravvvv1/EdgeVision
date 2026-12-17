"""Render saved images and measured event fields after the timed exchange."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = "#112940"
TEAL = "#006658"
AMBER = "#984406"
BLUE = "#104bb1"
MUTED = "#4c6273"


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size)


def picture(path, bounds, boxes, accept, origin=(0, 0), regions=(), canvas=(420, 480)):
    """Project original pixel coordinates into an aspect-preserving display panel."""
    with Image.open(path) as image:
        width, height = canvas
        scale = min(width / image.width, height / image.height)
        size = max(1, round(scale * image.width)), max(1, round(scale * image.height))
        panel = Image.new("RGB", canvas, "#dce6ed")
        pad = ((width - size[0]) // 2, (height - size[1]) // 2)
        panel.paste(image.resize(size, Image.Resampling.LANCZOS), pad)
    draw = ImageDraw.Draw(panel)
    labels = []
    for box in [*boxes, *regions]:
        x, y, end_x, end_y = [
            pad[i % 2] + round((v - origin[i % 2]) * size[i % 2] / bounds[i % 2])
            for i, v in enumerate(box["rect"])]
        if "roi_id" in box:
            color, label = BLUE, box["roi_id"]
        else:
            color = TEAL if box["source"] in ("preview", "full") else BLUE
            if box["confidence"] < accept:
                color = AMBER
            label = f"{box['label']} {box['confidence']:.2f}"
        draw.rectangle((x, y, end_x-1 if end_x>x else x, end_y-1 if end_y>y else y),
                       outline=color, width=3)
        face = font(14, True)
        length = int(draw.textlength(label, font=face)) + 12
        left = max(0, min(width-length, x))
        top = max(0, y-22)
        for _ in range(15):
            if not any(left < r and left+length > l and abs(top-t)<23 for l, t, r in labels):
                break
            top = (top + 23) % (height-22)
        labels.append((left, top, left+length))
        draw.rectangle((left, top, left+length, top+21), fill=color)
        draw.text((left+5, top), label, fill="white", font=face)
    return panel


def render(folder, report):
    result = report["result"]
    settings = report["config"]["settings"]
    events = report["events"]
    regions = result["regions"]
    accepted = settings["accept"]
    bounds = result["original_size"]
    crops = [r for r in regions if (folder / (r["roi_id"] + ".jpg")).exists()]
    sheet = Image.new("RGB", (1360, 850 + len(crops)*200), "#f1f5f8")
    draw = ImageDraw.Draw(sheet)

    def text(x, y, value, size=18, color=INK, bold=False):
        draw.text((x, y), value, fill=color, font=font(size, bold))

    variant = result["variant"]
    text(32, 16, f"EdgeVision   /   {variant}     {result['detector']['model']}", 32, bold=True)
    text(32, 66, "Local HTTP demonstration     |     Scores are detector outputs. No ground-truth comparison.", 18, MUTED)
    text(960, 25, f"{report['total']:,} B    /    {report['transaction_ns']/1e6:.2f} ms", 24, TEAL, True)
    text(960, 63, "POST bodies and time to last receipt", 16, MUTED)
    grants = {r["roi_id"] for r in result["requests"]}
    requested = [r for r in regions if r["roi_id"] in grants]
    panels = [
        ("01   Initial scores", "preview.jpg", result["initial"], []),
        (f"02   Requested regions  ({len(requested)})", "original.png", [], requested),
        ("03   Merged detections", "original.png", result["detections"], [])]
    for i, (label, path, boxes, rois) in enumerate(panels):
        x = 32 + i*438
        text(x, 108, label, 21, bold=True)
        sheet.paste(picture(folder/path, bounds, boxes, accepted, regions=rois), (x, 146))
    text(32, 636, "Teal   accepted initial", 16, TEAL, True)
    text(253, 636, "Amber   uncertain", 16, AMBER, True)
    text(470, 636, "Blue   requested region or crop detection", 16, BLUE, True)
    initial = result["timings_ns"].get("initial_detection_ns")
    text(938, 636, f"Initial inference   {initial/1e6:.2f} ms" if initial is not None
         else "Initial inference timed out", 16)
    for index, region in enumerate(crops):
        y = 677 + index*200
        roi = region["roi_id"]
        x1, y1, x2, y2 = region["rect"]
        path = folder / f"{roi}.jpg"
        panel = picture(path, (x2-x1, y2-y1), result["crops"].get(roi, []),
                        accepted, origin=(x1, y1), canvas=(420, 180))
        panel.save(folder / f"{roi}-detections.png")
        sheet.paste(panel, (32, y))
        text(470, y+9, f"{roi}    /    {region['state'].upper()}", 22, BLUE, True)
        text(470, y+52, f"Original crop   {x2-x1} x {y2-y1} px     |     JPEG   {path.stat().st_size:,} B")
        elapsed = result["timings_ns"].get(roi + "_detection_ns")
        if elapsed is not None:
            text(470, y+89, f"Crop inference   {elapsed/1e6:.2f} ms")
        text(470, y+130, "A recovered region may contain a duplicate or false detection.", 17, MUTED)
    y = sheet.height - 155
    draw.rectangle((0, y, sheet.width, sheet.height), fill=INK)
    posts = [e for e in events if e["path"] == "/crops"]
    steps = [("Camera  >  Server", f"Frame   {events[0]['up']:,} B"),
             ("Server  >  Camera", f"Reply   {events[0]['down']:,} B"),
             ("Camera  >  Server", f"Crops   {sum(e['up'] for e in posts):,} B"),
             ("Server  >  Camera", f"Receipts   {sum(e.get('down',0) for e in posts):,} B")]
    for i, (direction, amount) in enumerate(steps):
        text(32+i*332, y+18, direction, 17, "#abcfdd")
        text(32+i*332, y+49, amount, 21, "white", True)
    text(32, y+102, f"Initial JPEG   {events[0]['jpeg']:,} B     |     HTTP POST round trips   "
         f"{sum(e['http_ns'] for e in events if e['path'] in ('/frames','/crops'))/1e6:.2f} ms"
         f"     |     Result inspection   {report['with_inspection']-report['total']:,} B", 17, "white")
    sheet.save(folder / "comparison.png")
