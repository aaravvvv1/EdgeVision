"""Download only selected train members from the official ZIP. No extraction of paths."""
import hashlib
import io
import json
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

URL = "https://motchallenge.net/data/MOT17.zip"
ROOT = Path("data/raw/mot17")
LOCAL = threading.local()
# Source, sequence length, frame rate, camera. See MOTChallenge Table 9.
SOURCES = {"02": (600,30,"static"), "10": (654,30,"moving"),
           "04": (1050,30,"static"), "05": (837,14,"moving"),
           "09": (525,30,"static"), "11": (900,30,"moving")}


class Remote(io.RawIOBase):
    size = 5860214001
    pos = 0

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.size][whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, n=-1):
        end = self.size if n < 0 else min(self.size, self.pos+n)
        if end == self.pos:
            return b""
        if not 0 < end-self.pos < 20_000_000:
            raise ValueError("unexpected range")
        if not hasattr(LOCAL, "session"):
            LOCAL.session = requests.Session()
            LOCAL.session.mount("https://", requests.adapters.HTTPAdapter(max_retries=3))
        span = f"bytes={self.pos}-{end-1}"
        with LOCAL.session.get(URL, headers={"Range": span}, stream=True, timeout=45) as r:
            if r.status_code != 206 or r.headers.get("Content-Range") != f"bytes {self.pos}-{end-1}/{self.size}":
                raise ValueError("source or range support changed")
            data = r.content
            if len(data) != end-self.pos:
                raise IOError("short read")
            self.pos = end
            return data


def fetch(info):
    import struct
    import zlib

    file = ROOT / info.filename.split("/train/")[1]
    file.parent.mkdir(exist_ok=True, parents=True)
    if file.exists():
        data = file.read_bytes()
    else:
        stream = Remote()
        stream.seek(info.header_offset)
        raw = stream.read(info.compress_size+1024)
        name, extra = struct.unpack_from("<HH", raw, 26)
        offset = 30 + name + extra
        if raw[:4] != b'PK\x03\x04' or raw[30:30+name].decode() != info.filename:
            raise ValueError("ZIP header mismatch")
        data = raw[offset:offset+info.compress_size]
        if info.compress_type == zipfile.ZIP_DEFLATED:
            data = zlib.decompress(data, -15)
    if len(data) != info.file_size or zlib.crc32(data) != info.CRC:
        raise ValueError(f"checksum failed {file}")
    if not file.exists():
        file.write_bytes(data)
    return file.as_posix(), hashlib.sha256(data).hexdigest()


def main():
    manifest = dict(url=URL, license="CC BY-NC-SA 3.0", annotation="MOT17 one-based xywh",
                    classes={"1":"person (COCO 0)"}, sequences={}, sha256={})
    with zipfile.ZipFile(Remote()) as z, ThreadPoolExecutor(4) as pool:
        for code, (length, fps, camera) in SOURCES.items():
            seq = f"MOT17-{code}-FRCNN"
            starts = [1 + i*length//4 for i in range(4)]
            blocks = [list(range(k+1,k+16)) for k in starts]
            names = ["gt/gt.txt", "seqinfo.ini"]
            names += [f"img1/{k:06d}.jpg" for start in starts for k in range(start,start+16)]
            infos = [z.getinfo(f"MOT17/train/{seq}/{name}") for name in names]
            if sum(i.file_size for i in infos) > 25_000_000:
                raise ValueError("unexpected subset size")
            manifest["sha256"].update(pool.map(fetch, infos))
            manifest["sequences"][seq] = dict(split="validation" if code in ("02","10") else "held",
                                               fps=fps, camera=camera, context=starts, blocks=blocks)
            print(seq, (ROOT/seq/"seqinfo.ini").read_text(), flush=True)
    Path("data/splits/mot.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
