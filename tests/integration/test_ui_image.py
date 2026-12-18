"""Scripted camera and synthetic still fixtures only."""
from io import BytesIO
from PIL import Image
import pytest
from edgevision.dashboard import media, scenarios
from edgevision.dashboard.analysis import analyze, comparison, montage
from edgevision.dashboard.settings import Options


def encoded(fmt="JPEG"):
    data = BytesIO()
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB",(80,60),"teal").save(data,fmt,exif=exif)
    return data.getvalue()


@pytest.mark.parametrize("fmt",["JPEG","PNG","WEBP"])
def test_image(fmt):
    assert media.decode_image("test."+fmt,encoded(fmt)).shape == (80,60,3)


@pytest.mark.parametrize("name,data",[("x.jpg",b""),("x.jpg",b"not an image"),
                                      ("x.png",encoded()),("x.bmp",encoded()),("x.jpg",encoded()[:200])])
def test_bad_image(name,data):
    with pytest.raises(ValueError):
        media.decode_image(name,data)


def test_oversized(monkeypatch):
    monkeypatch.setattr(media,"PIXELS",100)
    with pytest.raises(ValueError):
        media.decode_image("x.jpg",encoded())


def test_comparison():
    with scenarios.fixture_server() as port:
        samples = analyze(scenarios.scene(),Options(),True,port)
    assert len({s.report["source_pixels_sha256"] for s in samples})==1
    assert all(s.report["frame"]["motion_grid"] is None for s in samples)
    rows = comparison(samples)
    assert [r["mode"] for r in rows]==["B0","B1","B2","P"]
    assert rows[-1]["recovered"]==1 and rows[-1]["timely"]
    assert rows[0]["fewer_B_vs_B0_pct"]==0
    assert Image.open(BytesIO(montage(samples))).size==(1280,920)
    samples[0].report["client_timely"]=False
    assert all(r["fewer_B_vs_B0_pct"] is None for r in comparison(samples))
