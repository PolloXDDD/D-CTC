"""Additional descriptive tests for P17 and P18, after the primary data were seen."""

import json
from math import exp, sqrt
from statistics import covariance, mean, variance

from scipy.stats import t

from .jobs import DATA, source


def fieller(early, late):
    """Invert a paired Student test for a bounded interval on the signed ratio."""
    n = len(early)
    if n != len(late) or n < 3:
        raise ValueError("inconsistent pairs")
    x, y = mean(early), mean(late)
    k = float(t.ppf(1 - 0.01 / 4, n - 1)) ** 2 / n
    a = y * y - k * variance(late)
    u = x * y - k * covariance(early, late)
    c = x * x - k * variance(early)
    if a <= 0 or u * u < a * c:
        raise ValueError("not a finite Fieller interval")
    root = sqrt(u * u - a * c)
    return {
        "ratio": x / y,
        "lo": (u - root) / a,
        "hi": (u + root) / a,
        "coverage": 0.995,
    }


def majority(p):
    a, b, c = p
    return a * b + b * c + c * a - 2 * a * b * c


def support(folder):
    totals = [0, 0, 0]
    triple = outside = n = 0
    rows = source(folder / "manifest.json")["schedule"]
    by_arm = {}
    for arm in (0, 1):
        totals = [0] * 3
        triple = outside = n = 0
        with (folder / "shots.jsonl").open() as bits:
            for row, line in zip(rows, bits, strict=True):
                if row["arm"] != arm:
                    continue
                for outcome in json.loads(line)["bitstrings"]:
                    v = int(outcome, 2)
                    y = (v & 7) ^ (row["choice"] if arm == 0 else (v >> 3) & 7)
                    n += 1
                    for i in range(3):
                        totals[i] += (y >> i) & 1
                    triple += (-1) ** (3 - y.bit_count())
                    outside += int(y.bit_count() >= 2)
        by_arm[str(arm)] = {
            "n": n,
            "one_frequencies": [a / n for a in totals],
            "triple_sign": triple / n,
            "outside": outside / n,
            "identity": 0.5 + (sum(2 * v - n for v in totals) - triple) / (4 * n),
        }
    return by_arm


def stress(folder):
    stats = source(folder / "analysis.json")["stats"]
    meta = source(folder / "manifest.json")
    snapshot = meta["device_snapshot"]
    duration = snapshot["dt_seconds"] * 8192
    times = [snapshot["qubits"][str(j)]["T1_seconds"] for j in meta["layout"][1::2]]
    scale = [exp(-duration / value) for value in times]
    comparisons = []
    shifts = []
    for code in (0, 1):
        short, long = (
            [stats[f"bit_{i}_c{code}_d{delay}"]["mean"] for i in range(3)]
            for delay in range(2)
        )
        pred = [code + (p - code) * f for p, f in zip(short, scale, strict=True)]
        comparisons.append(
            {
                "coding": code,
                "short": short,
                "long": long,
                "predicted_after_extra_delay": pred,
                "max_absolute_error": max(
                    abs(a - b) for a, b in zip(pred, long, strict=True)
                ),
                "majority_from_marginals_only": majority(long),
                "measured_majority": stats[f"early_c{code}_d1"]["mean"],
            }
        )
        shifts.append(majority(pred) - majority(short))
    return {
        "extra_delay_s": duration,
        "memory_T1_s": times,
        "nominal_independent_decay_interaction": 1
        - 2 * majority([v / 2 for v in scale]),
        "measured_short_input_decay_interaction": shifts[1] - shifts[0],
        "comparisons": comparisons,
        "fieller": fieller(
            stats["early_contrast"]["blocks"], stats["late_contrast"]["blocks"]
        ),
    }


def supplemental():
    return {
        "p17-kingston": support(DATA / "p17-kingston"),
        **{run: stress(DATA / run) for run in ("p18-kingston", "p18r-marrakesh")},
    }


if __name__ == "__main__":
    print(json.dumps(supplemental(), indent=2))
