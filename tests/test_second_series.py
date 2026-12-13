"""Numerical and integrity checks on actual records from the second series."""

import csv
import io
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import sqrt

import pytest
from scipy.stats import binomtest

from dctc.analyze import analyze
from dctc.counts import write_counts
from series2 import memory, optics, rotation, spins
from series2.jobs import DATA, ROOT, combined, source


def close_values(computed, stored):
    if isinstance(stored, dict):
        assert set(stored) == set(computed)
        for key in stored:
            close_values(computed[key], stored[key])
    elif isinstance(stored, list):
        for x, y in zip(computed, stored, strict=True):
            close_values(x, y)
    elif isinstance(stored, float):
        assert computed == pytest.approx(stored, abs=1e-11)
    else:
        assert computed == stored


def test_ledger_and_counts():
    csv_string = combined()
    assert csv_string == (ROOT / "results/all-jobs.csv").read_text()
    current = list(csv.DictReader(io.StringIO(csv_string)))
    assert len(current) == 23
    assert sum(int(p["shots"]) for p in current) == 945920
    assert sum(int(p["circuit_instances"]) for p in current) == 11216
    assert sum(int(p["qpu_seconds"]) for p in current) == 323
    out = io.StringIO()
    write_counts(out, DATA)
    assert out.getvalue() == (DATA / "counts.csv").read_text()
    out.seek(0)
    assert sum(int(c["count"]) for c in csv.DictReader(out)) == 428544


@pytest.mark.parametrize("name", ["p13-kingston", "p13r-fez"])
def test_second_series_IBM(name):
    folder = DATA / name
    ref = source(folder / "analysis.json")
    close_values(json.loads(analyze(folder)), ref)
    assert ref["controls_pass"] and not ref["forward_flag"] and ref["zero_excluded"]
    # A second decoder of W via integer counts and direct bit masks.
    numer = [0, 0, 0, 0]
    denom = [0, 0, 0, 0]
    with (DATA / "counts.csv").open() as fp:
        for row in csv.DictReader(fp):
            if row["run"] != name or row["arm"] != "0" or row["a"] == "0":
                continue
            count = int(row["count"])
            outcome = int(row["outcome_decimal"])
            offset = 0 if row["a"] == "1" else 2
            sign = int(row["h"]) if offset == 0 else 1
            for bit in (0, 1):
                numer[offset + bit] += count * sign * (1 - 2 * ((outcome >> bit) & 1))
                denom[offset + bit] += count
    ey, fy, ez, fz = [a / b for a, b in zip(numer, denom, strict=True)]
    assert ey - fy / sqrt(2) + ez - (1 + fz) / 2 == pytest.approx(
        ref["stats"]["W"]["mean"], abs=1e-14
    )
    chunks = source(folder / "timing.json")
    assert len(chunks) == 1 and chunks[0]["pubs"] == list(range(720))
    manifest = source(folder / "manifest.json")
    lookup = source(folder / "circuits.json")
    c, e, f = manifest["layout"]
    prefixes = {}
    for key, circuit in lookup.items():
        s, h, _a, arm = map(int, key.split(","))
        if arm < 2:
            before = circuit.rsplit("barrier", 1)[0]
            assert prefixes.setdefault((s, h), before) == before
            assert circuit.count("cz ") == 6
        if arm == 0:
            assert f"measure ${c};" not in circuit
            assert f"measure ${e};" in circuit and f"measure ${f};" in circuit


def test_spin_reanalysis():
    d = DATA / "p14-spins"
    results = spins.analyze(source(d / "aggregate.json"))
    assert results == source(d / "analysis.json")
    assert [results[k]["test_correct"] for k in ("A_to_B", "B_to_A")] == [148, 151]


def test_hypergeometric_by_enumeration():
    for n in range(7):
        for g in range(n + 1):
            for b in range(n + 1):
                outcomes = Counter()
                guesses = set(range(g))
                for trial in combinations(range(n), b):
                    outcomes[n - len(guesses.symmetric_difference(trial))] += 1
                assert spins.overlap(n, g, b) == outcomes


def test_earth_and_optical_archives():
    d = rotation.STORE
    obj = rotation.analyze(
        (d / "Measurement_Model.txt").read_bytes(), (d / "earth.csv").read_text()
    )
    close_values(obj, source(d / "analysis.json"))
    for lod in obj["earth_rate"]["range_lod_ms"]:
        t = rotation.travel(lod)
        assert t["shorter_seconds"] > 0
        dsec = t["difference_ns"] * 1e-9
        assert t["longer_seconds"] - t["shorter_seconds"] == pytest.approx(
            dsec, abs=1e-15
        )
        assert dsec / (t["longer_seconds"] + t["shorter_seconds"]) == pytest.approx(
            t["beta"], abs=1e-18
        )
    q = optics.analyze((optics.ROOT / "ports.csv").read_text())
    close_values(q, source(optics.ROOT / "analysis.json"))
    assert round(q["per_run_mean"], 5) == 0.99639
    assert round(q["minimum_run_and_pair"][0], 4) == 0.9895
    assert round(q["maximum_run_and_pair"][0], 5) == 0.99997


@pytest.mark.parametrize("m,s", [(0, 0), (7, 3), (100, 10), (1445, 1), (4096, 60)])
def test_sign_probability(m, s):
    exact = memory.exact_tail(m, s)
    ref = binomtest((m + s) // 2, m).pvalue if m else 1.0
    assert exact == pytest.approx(ref, abs=1e-12)


def test_memory_pulse_design():
    raw = memory.load(DATA / "p12-first" / "early.json")
    unequal = sum(
        a != b for a, b in zip(raw["bits"][0::2], raw["bits"][1::2], strict=True)
    )
    assert unequal == 1445
    assert Fraction(unequal, memory.N) < Fraction(1, 2)
    assert (
        memory.round_after(memory.load(DATA / "p12-first" / "push.json")["timestamp"])
        == 6723910
    )


def test_all_signatures_and_classical_results():
    from dctc.temporal import sign_tail

    root = DATA / "p12-first"
    d = memory.analyze(root)
    assert d == source(root / "analysis.json")
    assert d["controls_pass"] and not d["flag"]
    assert d["early_selected_matches"] == 2032 and d["early_untouched_matches"] == 2083
    assert sign_tail(d["per_round_sign_sums"], 51) == 867849920
    assert d["D_exact_p"] == pytest.approx(
        binomtest((1445 - 51) // 2, 1445).pvalue, abs=1e-13
    )
    assert d["selected_exact_p"] == pytest.approx(
        binomtest(2032, 4096).pvalue, abs=1e-13
    )


def test_algebraic_cycle_table():
    from series2.cycle import g, label

    plan = (ROOT / "series2/protocols/17-cycle.md").read_text()
    for x in range(8):
        row = [label(x)] + [label(g(x ^ k)) for k in (0, 4, 2, 1)] + [label(g(x))]
        assert "| " + " | ".join(row) + " |" in plan
        assert [y for y in range(8) if g(x ^ y) == y] == [g(x)]
        assert g(x).bit_count() <= 1 and (g(x) ^ 7).bit_count() >= 2
        # A deterministic finite map with a nontrivial cycle would give
        # another invariant distribution. Check the four supported columns.
        if x not in (0, 7):
            for k in (0, 1, 2, 4):
                assert g(x ^ g(x ^ g(x ^ k))) == g(x)
        else:
            assert sorted(g(x ^ k) for k in (1, 2, 4)) == [1, 2, 4]


@pytest.mark.parametrize("name", ["p17-kingston", "p18-kingston", "p18r-marrakesh"])
def test_three_party_controls(name):
    folder = DATA / name
    ref = source(folder / "analysis.json")
    close_values(json.loads(analyze(folder)), ref)
    assert ref["controls_pass"] and not ref["forward_flag"]
    qasm = source(folder / "circuits.json")
    for key, listing in qasm.items():
        assert listing.count("cz ") == 39
        assert listing.count(" = measure ") == 9
        assert listing.count("if (") == 3
        if name.startswith("p18") and key.endswith(",1"):
            prefix = qasm[key[:-1] + "0"].rsplit("barrier", 1)[0]
            assert listing.rsplit("barrier", 1)[0] == prefix
    # Reconstruct primary contrasts with the displayed register string
    # using the published truth table instead of the bitwise formula.
    target = ["000", "100", "001", "001", "010", "100", "010", "000"]
    n = Counter()
    tally = Counter()
    late = Counter()
    rows = source(folder / "manifest.json")["schedule"]
    for row, line in zip(
        rows, (folder / "shots.jsonl").read_text().splitlines(), strict=True
    ):
        for shot in json.loads(line)["bitstrings"]:
            chars = shot[::-1]
            x = chars[3:6]
            if name.startswith("p17"):
                if row["arm"] or row["choice"] in (0, 7):
                    continue
                x = format(row["choice"], "03b")[::-1]
            station = int(chars[:3], 2) ^ int(x, 2)
            if name.startswith("p17"):
                n[0] += 1
                tally[0] += station == int(target[int(x, 2)], 2)
            else:
                r = row["invert"]
                n[r] += 1
                tally[r] += station.bit_count() > 1
                late[r] += chars[-3:].count("1") > 1
    if name.startswith("p17"):
        assert (tally[0], n[0]) == (2406, 18432)
    else:
        for key, v in [("early_contrast", tally), ("late_contrast", late)]:
            assert v[1] / n[1] - v[0] / n[0] == pytest.approx(
                ref["stats"][key]["mean"], abs=1e-12
            )


def test_extra_measurement_checks():
    from series2.diagnostics import supplemental

    scores = supplemental()
    close_values(scores, source(DATA / "cycle-diagnostics.json"))
    for arm in scores["p17-kingston"].values():
        assert arm["outside"] == arm["identity"]
    for name in ("p18-kingston", "p18r-marrakesh"):
        diag = scores[name]
        assert diag["fieller"]["lo"] < 0 < diag["fieller"]["hi"]
        stat = source(DATA / name / "analysis.json")["stats"]["early_interaction"]
        assert (
            0 < stat["lo"] < diag["nominal_independent_decay_interaction"] < stat["hi"]
        )
