"""The Fourier coefficients below are derived again from archived measurements."""

import json
from math import sqrt

import pytest

from dctc.analyze import analyze
from series2.jobs import DATA, source


def test_measured_harmonic_and_echo():
    folder = DATA / "p23-fez"
    a = source(folder / "analysis.json")
    b = json.loads(analyze(folder))
    for k, r in b["stats"].items():
        for key, value in r.items():
            assert a["stats"][k][key] == pytest.approx(value)
    assert b["filter"] == pytest.approx(a["filter"])
    m = source(folder / "manifest.json")
    counts = [[[0] * 8 for _ in range(3)] for _ in range(8)]
    for row, line in zip(
        m["schedule"], (folder / "shots.jsonl").read_text().splitlines(), strict=True
    ):
        v = json.loads(line)["bitstrings"]
        assert len(v) == 48 and set(v) <= {"0", "1"}
        counts[row["block"]][row["arm"]][row["k"]] += v.count("0") - v.count("1")
    q = 1 / sqrt(2)
    w = [0, q, -1, q, 0, -q, 1, -q]
    for j, key in enumerate(["X_sin_3", "Z_sin_3", "echo_sin_3"]):
        vals = [
            sum(c * k for c, k in zip(tab[j], w, strict=True)) / (4 * 4 * 48)
            for tab in counts
        ]
        assert vals == pytest.approx(a["stats"][key]["blocks"], abs=1e-12)
    assert len(m["schedule"]) == 768
    assert source(folder / "audit.json")["QASM_matches"] == 768
    assert len(source(folder / "circuits.json")) == 96
