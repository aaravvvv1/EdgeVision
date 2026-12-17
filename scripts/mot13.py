"""Acquire only the independent Phase 5 subset. Never modify the Phase 4 manifest."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import zipfile
from mot_subset import fetch, Remote, URL, ROOT

SEQ = "MOT17-13-FRCNN"
CONTEXT = [1,376]


def main():
    path = Path("data/splits/mot13.json")
    ids = [n for start in CONTEXT for n in range(start,start+13)]
    names = ["gt/gt.txt","seqinfo.ini"] + [f"img1/{n:06d}.jpg" for n in ids]
    with zipfile.ZipFile(Remote()) as z, ThreadPoolExecutor(4) as pool:
        infos = [z.getinfo(f"MOT17/train/{SEQ}/{name}") for name in names]
        size = sum(i.file_size for i in infos)
        if size>12_000_000:
            raise ValueError("unexpected file size")
        hashes = dict(pool.map(fetch,infos))
    manifest = dict(source=URL,license="CC BY-NC-SA 3.0",sequence=SEQ,
                    context=CONTEXT,ids=ids,bytes=size,sha256=hashes)
    if path.exists():
        assert json.loads(path.read_text())==manifest
    else:
        path.write_text(json.dumps(manifest,indent=2))
    print(size,(ROOT/SEQ/"seqinfo.ini").read_text())


if __name__=="__main__":
    main()
