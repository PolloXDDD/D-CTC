"""Audit P22 without contacting the beacon services or opening fresh experimental ports."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from cryptography.exceptions import InvalidSignature

from series2.packet_recount import BASE, recount
from series2.packet_stats import stratified
from series2.packets import transform, verify
from series2.sources import clock, verify_nist, verify_sources


def record(name):
    return json.loads((BASE / (name + ".json")).read_text())


def test_two_bit_identity():
    for z in range(4):
        reverse = (z % 2) * 2 + z // 2
        assert all(transform(transform(t, z), z) == reverse for t in range(4))
        assert [y for y in range(4) if transform(y, z) == y] == [reverse]
    assert stratified([(2, 2, 2)], 4)["upper_p"] == pytest.approx(1 / 6)


def test_two_clocks():
    pub = record("push")
    first, rd = clock(pub)
    assert first == datetime.fromisoformat("2026-12-13T16:48:00+00:00")
    assert rd == 6724982
    gap = (first - datetime.fromisoformat(pub["timestamp"])).total_seconds()
    assert 180 <= gap < 240
    assert len(record("early")["rows"]) == 2048
    assert Path(BASE / "early.json").is_file()


def test_signed_packets_and_decoder():
    a = verify(BASE)
    b = recount()
    assert a["n"] == 2048 == len(record("late")["rows"])
    assert a["checks_passed"]
    assert a["groups"] == b["counts"]
    assert (a["connected"], a["hits_connected"], a["hits_interrupted"]) == (
        b["connected"],
        b["connected_hits"],
        b["all_hits"] - b["connected_hits"],
    )
    for name, k in (("stratified", ""), ("whole_pulse", "whole_")):
        for label, key in (
            ("upper_p", "upper"),
            ("two_sided_p", "two" if k else "two_sided"),
        ):
            assert a[name][label] == pytest.approx(b[k + key], abs=1e-11)
    assert a["quarter_two_sided_p"] == pytest.approx(b["pooled_two"], abs=1e-11)


def test_false_record_rejected():
    pub = record("push")
    data = record("pulses")
    n = data["nist"][0]
    stamp = datetime.fromisoformat(n["timeStamp"])
    with pytest.raises(ValueError):
        verify_nist(n, stamp + timedelta(minutes=1))
    n["localRandomValue"] = format(int(n["localRandomValue"], 16) ^ 1, "0128X")
    with pytest.raises(InvalidSignature):
        verify_nist(n, stamp)
    data = record("pulses")
    r = data["drand"][0]
    r["randomness"] = format(int(r["randomness"], 16) ^ 1, "064x")
    with pytest.raises(ValueError):
        verify_sources(pub, data)


def test_sensitivity_and_chain():
    from series2.packet_limit import bounds

    limits = bounds()
    assert all(limits["adjacent_nist_precommitments"])
    assert limits["p_at_limit"] == pytest.approx(0.01)
    assert limits["iid_trial_fraction_upper"] == pytest.approx(0.05701087326526)
    assert not any(limits["all_connected_match_by_minute"])
    assert limits["iid_whole_minute_fraction_upper_if_none"] == pytest.approx(
        0.43765867480965
    )
    for k, v in limits.items():
        assert v == pytest.approx(record("limits")[k])
