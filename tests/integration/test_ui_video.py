"""Small generated AVI for video workflow checks. No accuracy labels."""
from dataclasses import replace
import time
import cv2
import pytest
from edgevision.dashboard import scenarios, video_worker as video
from edgevision.dashboard.settings import Options, Profile


@pytest.fixture
def clip(tmp_path,monkeypatch):
    monkeypatch.setattr(video,"TEMP",tmp_path/"transient")
    path = tmp_path/"fixture.avi"
    writer = cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"MJPG"),10.,(800,480))
    for i in range(8):
        frame = scenarios.scene()
        frame[:,10*i:10*i+30] = 255
        writer.write(frame)
    writer.release()
    return video.inspect_video(path.name,path.read_bytes())


def wait(test):
    until = time.monotonic()+6
    while not test():
        assert time.monotonic()<until
        time.sleep(.03)


def test_sampling_and_export(clip,tmp_path):
    assert clip.count==8 and clip.estimate(3)==3
    with scenarios.fixture_server() as port:
        run = video.Run(clip,Options(stride=3),port)
        wait(lambda: len(run.samples)==1)
        run.pause.set()
        wait(lambda: run.state=="Paused")
        run.options = replace(run.options,network=Profile(up_mbps=5,down_mbps=5))
        run.pause.clear()
        run.worker.join(8)
        assert run.state=="Complete" and len(run.samples)==3
        frames = [s.report["frame"] for s in run.samples]
        assert frames[0]["motion_grid"] is None and frames[1]["motion_grid"]
        assert [f["policy"]["link"]["up_mbps"] for f in frames]==[2,5,5]
        assert [s.report["source_index"] for s in run.samples]==[0,3,6]
        output = video.export_video(run.samples)
        with video.opened(output,".avi") as cap:
            assert cap.get(cv2.CAP_PROP_FPS)==2 and cap.get(cv2.CAP_PROP_FRAME_COUNT)==3
            assert all(cap.read()[0] for _ in frames)
    assert not list(video.TEMP.iterdir()) and (tmp_path/"fixture.avi").is_file()


def test_stop_and_history(clip):
    with scenarios.fixture_server() as port:
        run = video.Run(clip,Options(stride=1,budget=20000,deferred=True),port)
        wait(lambda: len(run.samples)>=2)
        assert run.recover() is None
        run.stop.set()
        run.worker.join(4)
        assert not run.active and run.state=="Stopped"
        assert len(run.client.cache.entries)==1
        run.options = replace(run.options,network=Profile(up_mbps=5,down_mbps=5))
        assert run.recover()["revision"]==1
    assert not list(video.TEMP.iterdir())


@pytest.mark.parametrize("data",[b"",b"invalid",b"RIFF1234AVI bad codec"])
def test_bad_video(tmp_path,monkeypatch,data):
    monkeypatch.setattr(video,"TEMP",tmp_path)
    with pytest.raises(ValueError):
        video.inspect_video("x.avi",data)
    assert not list(tmp_path.iterdir())


def test_limits(clip,monkeypatch):
    monkeypatch.setattr(video,"DURATION",.5)
    with pytest.raises(ValueError):
        video.inspect_video(clip.name,clip.data)
