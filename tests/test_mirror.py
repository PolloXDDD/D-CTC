"""The measurements can be checked offline. Use --download for the hash-checked trace audit."""

import json

import numpy as np
import pytest

from series2.mirror import STORE, past_difference, reduce_observations, summarize

RECORD = json.loads((STORE / "measurements.json").read_text())


def test_mirror_index_and_phases():
    assert summarize(RECORD) == json.loads((STORE / "analysis.json").read_text())
    for trace in RECORD.values():
        assert trace["samples"] == 100000
        phases = trace["same_phase_pre_mv"]
        assert len(phases) == 9 and max(phases) < 0
        controls = trace["pre_control_by_lag_ns"]
        assert controls["1000"]["r"] > 0.99
        for off in ("950", "1050"):
            assert abs(controls[off]["r"]) < 0.32
            assert (
                controls[off]["rms_difference_mv"]
                > 10 * controls["1000"]["rms_difference_mv"]
            )
        for row in trace["measurements"][1:]:
            assert row["gap_ns"] > 0
            assert row["pre_abs_max_around_median_mv"] <= 1.625
            if row["cycles_back"] == 1:
                assert row["pre_abs_max_around_median_mv"] <= 1.5
            assert all(abs(amp) > 16 for _, amp in row["negative_ns_mv"])


def test_apparent_early_dips_are_preserved():
    assert {
        k: v["measurements"][0]["negative_ns_mv"][0][0]
        for k, v in RECORD.items()
        if v["measurements"][0]["gap_ns"] < 0
    } == {"tau_15": -6943.2, "tau_35": -7921.4}
    single = summarize(RECORD)["single"]
    assert single["small_large_then_large_small"] == 10
    assert single["lag_1_gap_ns"] == 31.2
    assert single["gap_range_ns"] == [31.0, 31.4]


def test_background_subtraction_reads_only_the_past():
    t = np.arange(6)
    x = np.array([4, 1, 8, 2, 0, 1])
    z, y = past_difference(t, x, 2)
    assert z.tolist() == [2, 3, 4, 5] and y.tolist() == [4, 1, -8, -1]
    x[-1] = 107
    assert past_difference(t, x, 2)[1][:-1].tolist() == y[:-1].tolist()
    for lag in (-1, 6):
        with pytest.raises(ValueError):
            past_difference(t, x, lag)
    with pytest.raises(ValueError):
        reduce_observations(b"bad hash")
