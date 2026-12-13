"""Exact conditional comparisons for P28. Fractions are taken only after convolution."""

from fractions import Fraction
from math import comb

from dctc.beacon import require
from series2.packet_stats import pulse_permutation


def conditional(blocks):
    values = [1]
    norm = 1
    mean = Fraction(0)
    actual = 0
    totals = []
    for rows in blocks:
        width = len(rows)
        n = sum(t for t, _ in rows)
        m = sum(e for _, e in rows)
        a = sum(t * e for t, e in rows)
        totals.append([width, n, m, a])
        if not width:
            continue
        mean += Fraction(n * m, width)
        actual += a
        weights = [comb(m, j) * comb(width - m, n - j) for j in range(min(m, n) + 1)]
        out = [0] * (len(values) + len(weights) - 1)
        for i, t in enumerate(weights):
            for j, w in enumerate(values):
                out[i + j] += t * w
        norm *= comb(width, n)
        values = out
    require(sum(values) == norm, "convolution")
    diff = abs(actual - mean)
    return {
        "strata": totals,
        "expected": float(mean),
        "observed": actual,
        "upper": sum(values[actual:]) / norm,
        "two_sided": sum(w for i, w in enumerate(values) if abs(i - mean) >= diff)
        / norm,
    }


def analyze(trials):
    require(len(trials) == 2048, "number of trials")
    counts = {}
    stats = {}
    blocks = [[] for _ in range(8)]
    for i, (x, r, a, z) in enumerate(trials):
        # Even and odd recurrent labels are 2-2z and 5-2z modulo 8.
        pair = int(x == (2 + 3 * (x % 2) - 2 * z) % 8)
        low = int(x < 4)
        blocks[i // 256].append((r, a, pair, low))
        key = ("original" if r else "copy") + ("_alias" if a else "_direct")
        d = counts.setdefault(key, {"rows": 0, "support": 0, "low_half": 0})
        d["rows"] += 1
        d["support"] += pair
        d["low_half"] += low
    targets = {
        "shared_support": [[(r, s) for r, a, s, l in group] for group in blocks],
        "direct_support_on_shared": [
            [(1 - a, s) for r, a, s, l in group if r] for group in blocks
        ],
        "shared_low_half": [[(r, l) for r, a, s, l in group] for group in blocks],
    }
    for label, rows in targets.items():
        intact = (
            rows
            if label != "direct_support_on_shared"
            else [[(1 - a, r * s) for r, a, s, l in group] for group in blocks]
        )
        primary = conditional(rows)
        second = pulse_permutation(intact)
        stats[label] = {
            "conditional": primary,
            "whole_blocks": second,
            "conditional_flag": primary["upper"] <= 0.01 / 3,
            "both_flag": max(primary["upper"], second["upper_p"]) <= 0.01 / 3,
        }
    return {"routes": counts, "tests": stats}
