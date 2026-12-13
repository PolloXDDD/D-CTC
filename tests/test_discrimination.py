"""Check logic and independently decode all the P26 observations."""

import json
from collections import Counter
from itertools import product
from statistics import mean

import pytest

from dctc.analyze import analyze
from dctc.designs import get_design
from series2.jobs import DATA, source


def test_counter_rule():
    for p, m, v in product(range(2), repeat=3):
        u = p ^ (m & (1 - v))
        assert (2 * u + v - 2 * p - m) % 4 == int(m != v)
    for basis, sign in product(range(2), repeat=2):
        advance = [0.5 if basis != j // 2 else int(sign != j % 2) for j in range(4)]
        assert [k for k, w in enumerate(advance) if not w] == [2 * basis + sign]
        assert (1 + advance[(2 * basis + sign - 1) % 4]) / 4 == (3 + sign) / 8


def test_compiled_programs():
    folder = DATA / "p26-kingston"
    circuits = source(folder / "circuits.json")
    common = set()
    for key, qasm in circuits.items():
        b, s, seed, arm = map(int, key.split(","))
        assert qasm.count("cz ") == (12 if not arm else 0)
        if not arm:
            common.add(qasm.split("barrier")[1])
        if seed < 2:
            assert (
                qasm.split("barrier")[0]
                == circuits[f"{b},{s},{seed},1"].split("barrier")[0]
            )
    assert len(common) == 1 and len(circuits) == 24
    assert get_design("p26").bits == "PMUV"


def test_all_discrimination_records():
    folder = DATA / "p26-kingston"
    result = source(folder / "analysis.json")
    data = json.loads(analyze(folder))
    for key, val in result["stats"].items():
        for stat, expected in val.items():
            assert data["stats"][key][stat] == pytest.approx(expected)
    stats = result["stats"]
    buckets = [Counter() for _ in range(16)]
    for line, r in zip(
        (folder / "shots.jsonl").read_text().splitlines(),
        source(folder / "manifest.json")["schedule"],
        strict=True,
    ):
        actual = json.loads(line)
        for outcome in actual["bitstrings"]:
            v, u, m, p = map(int, outcome)
            target = 2 * r["basis"] + r["sign"]
            enter = 2 * p + m
            finish = 2 * u + v
            c = buckets[r["block"]]
            if r["arm"]:
                c["reference"] += enter == target
            else:
                c["input_label"] += enter == target
                c["output_label"] += finish == target
                c["increment_valid"] += (finish - enter) % 4 in (0, 1)
                c["advanced"] += (finish - enter) % 4 == 1
    for k in (
        "input_label",
        "output_label",
        "advanced",
        "increment_valid",
        "reference",
    ):
        rates = [c[k] / (256 if k == "reference" else 512) for c in buckets]
        assert rates == stats[k]["blocks"]
        assert mean(rates) == stats[k]["mean"]
    assert sum(c["input_label"] for c in buckets) == 2147
    assert sum(c["output_label"] for c in buckets) == 3562
    assert result["controls_pass"] and not result["exceeds_ideal_filter"]
