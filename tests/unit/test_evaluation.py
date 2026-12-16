"""Hand-calculated synthetic examples. These never enter the MOT rows."""
import pytest
from edgevision.evaluation.metrics import ap, match, scores, live
from edgevision.evaluation.runner import dataset
import json

rect = (0,0,10,10)
person = dict(class_id=0,confidence=.8,rect=rect)
other = dict(person,rect=(10,10,20,20))


@pytest.mark.parametrize("preds,valid,ignore,expected",[
    ([person],{1:rect},[],(1,0,0)),
    ([other],{1:rect},[],(0,1,0)),
    ([person,person],{1:rect},[rect],(1,1,1)),
    ([],{1:rect},[],(0,0,0)),
    ([dict(person,class_id=2)],{1:rect},[],(0,0,0)),
    ([person],{},[rect],(0,0,0)),
    ([person],{},[],(0,1,0)),
    ([dict(person,rect=(0,0,4,10))],{1:rect},[],(0,1,0)),
    ([dict(person,rect=(0,0,5,10))],{1:rect},[],(1,0,0)),
])
def test_match(preds,valid,ignore,expected):
    hits,false,dups,_ = match(preds,valid,ignore)
    assert (len(hits),len(false),dups) == expected


def test_ranked():
    assert ap([(.1,1),(.8,0)],1) == .5
    assert ap([(.9,1),(.8,0),(.6,1)],2) == pytest.approx((51+50*2/3)/101)
    assert ap([],0) is None and ap([],3) == 0
    assert scores(0,0,3)["precision"] is None
    assert scores(0,0,3)["f1"] == 0
    assert scores(0,1,0)["recall"] is None
    assert live(dict(client_timely=False,delivered=[person])) == []


def test_alias(tmp_path):
    item = dict(context=[],blocks=[])
    path = tmp_path/"m.json"
    path.write_text(json.dumps(dict(sequences={"MOT17-02-FRCNN":item,"MOT17-02-SDP":item})))
    with pytest.raises(ValueError):
        dataset(path)
