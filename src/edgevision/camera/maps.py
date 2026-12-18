"""Draw retained evidence at the camera after measurement."""

from PIL import Image, ImageDraw
from ..common.inspection import COLORS, records
from .visual import font


def overlay(original, report, motion=False):
    base = original.copy()
    base.thumbnail((920, 620))
    w, h = base.size
    draw = ImageDraw.Draw(base, "RGBA")
    grid = report["frame"]["motion_grid"]
    if motion:
        if grid is None:
            draw.rectangle((0,0,w,32), fill="#152940")
            draw.text((6,4), "No temporal evidence", font=font(16), fill="white")
        else:
            for j,row in enumerate(grid):
                for i, strength in enumerate(row):
                    draw.rectangle((i*w/16,j*h/16,(i+1)*w/16,(j+1)*h/16),
                                   fill=(252,118,45,strength*3//4), outline=(255,255,255,55))
        return base
    draw.rectangle((0,0,w,h), fill=(54,66,86,145))
    layers = records(report)["layers"]
    occupied = []
    source_size = report["frame"].get("original_size",original.size)
    queued = report.get("retention",{}).get("queued",[])
    for item in layers:
        if item["state"]=="budget_skipped" and item.get("detail")=="request limit":
            item["state"] = "request_limit"
        color = COLORS[item["state"]]
        rect = [round(v*base.size[i%2]/source_size[i%2]) for i,v in enumerate(item["rect"])]
        draw.rectangle(rect, outline=color, width=3, fill=color+"42")
        left,top,right,bottom = rect
        if item["state"] == "inconclusive":
            for x in range(left-(bottom-top),right,10):
                draw.line((max(left,x),top+max(0,left-x),
                           min(right,x+bottom-top),min(bottom,top+right-x)),fill="#ffffff93")
        if item.get("roi_id") in queued and min(right-left,bottom-top)>8:
            draw.rectangle((left+3,top+3,right-3,bottom-3),outline="#9333ea",width=3)
        if item["state"] == "accepted_preview":
            continue
        label = item["label"] if len(layers) > 6 else item["label"] + " " + item["state"].replace("_"," ")
        width = int(draw.textlength(label,font=font(14)))+10
        x = max(0,min(rect[0],w-width))
        y = max(0,min(h-22,rect[1]))
        if any(x<end and x+width>start and abs(y-b)<22 for start,end,b in occupied):
            continue
        occupied.append((x,x+width,y))
        draw.rectangle((x,y,x+draw.textlength(label,font=font(14))+8,y+21), fill="#101929")
        draw.text((x+4,y), label, fill="white", font=font(14))
    sheet = Image.new("RGB", (max(620,w),h+140), "#101929")
    sheet.paste(base,((sheet.width-w)//2,0))
    draw = ImageDraw.Draw(sheet)
    for i,(label,color) in enumerate(COLORS.items()):
        x,y = 12+(i%3)*(sheet.width//3), h+8+24*(i//3)
        draw.rectangle((x,y+4,x+12,y+16),fill=color)
        caption = {"budget_skipped":"byte limit","deadline_skipped":"time limit",
                   "accepted_preview":"accepted prediction"}.get(label,label.replace("_"," "))
        draw.text((x+18,y),caption,font=font(14),fill="white")
    draw.text((12,h+108),"Candidate processing only. Unassessed areas may contain missed objects.",
              font=font(15,True),fill="#fcd34d")
    return sheet
