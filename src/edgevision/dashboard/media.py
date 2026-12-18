"""Decode local camera inputs. No user-provided path is opened."""
from io import BytesIO
from pathlib import Path
import os

import cv2
import numpy as np
from PIL import Image, ImageOps

IMAGE_MB = int(os.getenv("EDGEVISION_IMAGE_MB", "20"))
PIXELS = int(os.getenv("EDGEVISION_PIXELS", "20000000"))
FORMATS = {".jpg":"JPEG", ".jpeg":"JPEG", ".png":"PNG", ".webp":"WEBP"}


def check_size(name, data, allowed, limit):
    suffix = Path(name).suffix.lower()
    if suffix not in allowed:
        raise ValueError("Unsupported format. Choose a listed file type.")
    if not data or len(data) > limit * 1024**2:
        raise ValueError(f"Choose a nonempty file up to {limit} MiB.")
    return suffix


def dimensions(w,h):
    if min(w,h) <= 0 or max(w,h)>8192 or w*h>min(PIXELS,(128<<20)//3):
        raise ValueError(f"Dimensions exceed the camera limit of {PIXELS:,} pixels or 8,192 per side.")


def decode_image(name, data):
    suffix = check_size(name,data,FORMATS,IMAGE_MB)
    try:
        with Image.open(BytesIO(data), formats=[FORMATS[suffix]]) as im:
            dimensions(*im.size)
            if getattr(im,"is_animated",False):
                raise ValueError("Use a single still image.")
            im.verify()
        with Image.open(BytesIO(data), formats=[FORMATS[suffix]]) as im:
            visible = ImageOps.exif_transpose(im).convert("RGB")
            return cv2.cvtColor(np.asarray(visible),cv2.COLOR_RGB2BGR)
    except (Image.DecompressionBombError, SyntaxError, OSError, EOFError) as exc:
        raise ValueError("Cannot decode this image. Check its format and file integrity.") from exc
