"""Geometry, timing and live/historical attribution on synthetic data."""
from edgevision.evaluation.analysis import covers,union,summarize_frame
from edgevision.evaluation import analysis
from edgevision.camera.maps import overlay
from edgevision.common.inspection import COLORS
from PIL import Image, ImageColor


def test_union_and_center():
    assert union([])==0
    assert union([(1,1,4,4),(2,2,5,5)]) == 14
    assert covers((1,1,3,3),(0,0,2,2))
    assert not covers((0,0,1,1),(0,0,2,2))


def test_mapping_pixels():
    report = dict(frame=dict(camera_id="x",frame_id=1,motion_grid=None),
        result=dict(regions=[dict(roi_id="r1",state="deadline_skipped",rect=[10,10,110,110])]))
    picture = overlay(Image.new("RGB",(640,240)),report)
    assert picture.getpixel((110,70)) == ImageColor.getrgb(COLORS["deadline_skipped"])


def test_genuine_gain_and_late_loss(monkeypatch):
    monkeypatch.setattr(analysis,"truth",lambda *args: ({1:(0,0,10,10),2:(10,0,20,10)},[],{}))
    preview = dict(source="preview",class_id=0,rect=[0,0,10,10],confidence=.8)
    crop = dict(preview,source="r0",rect=[10,0,20,10])
    result = dict(initial=[preview],detections=[crop],timings_ns={"initial_detection_ns":1},
                  uplink_bytes=0,downlink_bytes=0)
    t = dict(result=result,client_timely=True,server_timely=True,events=[],delivered=[crop])
    row = dict(seq="fixture",frame=1,mode="P",profile="pilot",report=t)
    s,_ = summarize_frame(row)
    assert s["gains"]==s["lost"]==s["fusion_lost"]==1
    t["client_timely"]=False
    s,_ = summarize_frame(row)
    assert s["gains"]==0 and s["fn"]==2


def test_late_revision_does_not_count(monkeypatch):
    from edgevision.evaluation import history_analysis as history
    monkeypatch.setattr(history,"truth",lambda *a: ({1:(0,0,10,10)},[],{}))
    monkeypatch.setattr(history,"summarize_frame",lambda r: (
        dict(tp=0,fp=0,total=100,timely=1,attempt_ms=50,client_ms=50),{}))
    f = dict(camera_id="synthetic",frame_id=2,admitted_ns=1)
    rev = dict(**f,revision=1,receipt_ns=101,updated_ns=90,roi_id="r0",
               status="recovered",detail="",detections=[
                   dict(source="r0",class_id=0,confidence=.8,rect=[0,0,10,10])])
    data = dict(enabled=True,horizon_ns=100,polls=[rev],
                histories={"2":dict(revisions=[rev])},
                live=[dict(report=dict(frame=f),seq="fixture",frame=2)])
    assert history.historical(data)[0]["gains"]==0
    data["horizon_ns"]=101
    assert history.historical(data)[0]["gains"]==1
