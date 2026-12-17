"""Synthetic exact-pixel and budget fixtures."""
import pytest
from edgevision.camera.retention import RegionStore
from edgevision.camera.frame_cache import FrameCache
from edgevision.camera.encoding import jpeg
from edgevision.common.retention import Instruction

item = Instruction(roi_id="r1",rect=(16,8,48,24))


@pytest.mark.parametrize("limit,ok",[(1536,True),(1535,False)])
def test_pixels(frames,frame,response,limit,ok):
    now = 500
    cache = FrameCache(capacity=1,clock=lambda:now)
    cache.put(frame,frames[frame])
    store = RegionStore(limit,clock=lambda:now)
    assert store.keep(frame,item,600,cache)==ok
    if not ok:
        assert store.used==0
        return
    with pytest.raises(ValueError):
        store.keep(frame,item,600,cache)
    assert store.used==1536
    second = list(frames)[1]
    cache.put(second,frames[second])
    meta,data = store.serve(frame,response)
    assert meta.rect==item.rect and data==jpeg(frames[frame][8:24,16:48],95)
    assert not store.keep(second,item,600,cache)
    now = 600
    assert store.serve(frame,response)[0].status=="missing" and store.used==0
    with pytest.raises(ValueError):
        store.keep(second,item,600,cache)


@pytest.mark.parametrize("field,value",[("camera_id","wrong"),("admitted_ns",777)])
def test_wrong_identity(frames,frame,response,field,value):
    cache = FrameCache(clock=lambda:500)
    cache.put(frame,frames[frame])
    store = RegionStore(5000,clock=lambda:500)
    store.keep(frame,item,600,cache)
    wrong = frame.model_copy(update={field:value})
    grant = response.model_copy(update={field:value})
    assert store.serve(wrong,grant)[0].status=="missing"
    with pytest.raises(ValueError):
        store.serve(frame,grant)
    other = response.requests[0].model_copy(update={"bbox_norm":(0.,0.,1.,1.)})
    with pytest.raises(ValueError):
        store.serve(frame,response.model_copy(update={"requests":(other,)}))
    with pytest.raises(ValueError):
        store.keep(frame,Instruction(roi_id="bad",rect=(1,1,65,4)),600,cache)
