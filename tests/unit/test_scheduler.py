from edgevision.common.live import Settings
from edgevision.common.network import Profile
from edgevision.server.candidate import Candidate
from edgevision.server.scheduler import schedule


def run(variant="P", budget=50000, time=1000, link=Profile()):
    choices = [Candidate((0.,0.,.5,.5),"low_confidence",.5),
               Candidate((.6,.6,.7,.7),"both",.9,.9)]
    return schedule(choices, (200,200), variant, Settings(), link, budget, time, time, time)


def test_order():
    assert run() == run()
    assert run()[0]["roi_id"] == "r1"
    assert run("A2")[0]["roi_id"] == "r0"
    assert run("A3", time=1)[0]["state"] == "requested"


def test_admission():
    assert run(budget=100)[0]["state"] == "budget_skipped"
    assert run(time=40)[0]["state"] == "deadline_skipped"
    assert run(time=200, link=Profile(up_mbps=.5,rtt_ms=150))[0]["state"] == "deadline_skipped"
    assert run(time=75)[1]["state"] == "deadline_skipped"
    assert sum(x["cap"]+2048 for x in run()) <= 50000-256
