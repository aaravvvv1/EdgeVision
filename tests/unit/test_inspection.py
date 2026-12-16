from edgevision.common.inspection import summarize, records


def test_denominators():
    assert summarize([])["completion"] is None
    result = summarize([{"state":x} for x in
                        ["requested","recovered","inconclusive","expired","budget_skipped"]])
    assert result["completion"] == .4 and result["unresolved"] == 4
    assert result["budget_skipped"] == 1


def test_error_layers():
    report = dict(frame=dict(camera_id="cam",frame_id=1),error="timeout",
                  result=dict(regions=[dict(roi_id="r0",state="expired")]))
    assert records(report)["layers"][0]["state"] == "communication_error"
    assert records(report)["background"] == "not_assessed"
