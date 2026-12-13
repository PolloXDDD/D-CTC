import json
from collections import Counter
from fractions import Fraction as F

import pytest

from dctc.analyze import analyze
from series2.jobs import DATA, source


def test_stationary_flows():
    for r in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
        normalization = 1 + 4 * r * (1 - r)
        weights = [
            v / normalization for v in (1 - r, r, 2 * r * (1 - r), 2 * r * (1 - r))
        ]
        assert sum(weights) == 1
        assert (
            len(
                {
                    p * a
                    for p, a in zip(weights, (r, 1 - r, F(1, 2), F(1, 2)), strict=True)
                }
            )
            == 1
        )
        assert weights[0] - weights[1] == (1 - 2 * r) / normalization


def test_kingston_repetition():
    folder = DATA / "p27-kingston"
    original = source(DATA / "p26-kingston" / "circuits.json")
    measured = source(folder / "circuits.json")
    ends = set()
    for key, code in measured.items():
        b, s, seed, setting = map(int, key.split(","))
        if setting < 4:
            assert code == original[f"{b},{s},{seed},0"]
        else:
            parts = code.split("barrier")
            ends.add((parts[1], parts[3], parts[4]))
        assert code.count("cz ") == 12
    assert len(ends) == 1 and len(measured) == 64


def test_independent_contrasts():
    folder = DATA / "p27-kingston"
    a = source(folder / "analysis.json")
    replay = json.loads(analyze(folder))
    for key, stats in a["stats"].items():
        for k, val in stats.items():
            assert replay["stats"][key][k] == pytest.approx(val)
    totals = [Counter() for i in range(12)]
    for row, line in zip(
        source(folder / "manifest.json")["schedule"],
        (folder / "shots.jsonl").read_text().splitlines(),
        strict=True,
    ):
        k = row["setting"]
        if k in (4, 5, 6):
            continue
        at = totals[row["block"]]
        for b in json.loads(line)["bitstrings"]:
            v, _, m, p = map(int, b)
            if p == row["basis"]:
                if k < 4:
                    at["seed"] += (-1) ** row["seed"] * int(m == row["sign"])
                scale = 1 if k < 4 else -4
                at["W"] += scale * (-1) ** (m + row["sign"])
                at["L"] += scale * (-1) ** (v + row["sign"])
    assert a["stats"]["repeat"]["blocks"] == [c["seed"] / 256 for c in totals]
    for key, s in [("early", "W"), ("late", "L")]:
        assert a["stats"][key]["blocks"] == [c[s] / 1024 for c in totals]
    assert all(
        replay["primary_one_sided"][k] == pytest.approx(p)
        for k, p in a["primary_one_sided"].items()
    )
