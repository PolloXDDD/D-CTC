"""Score the three-party experiment from its returned classical registers."""

from collections import defaultdict
from statistics import mean

import numpy as np

from dctc.evidence import block_estimates, require


def g(o):
    """A is bit zero. Integer or array of measurement labels."""
    a = o & 1
    b = (o >> 1) & 1
    c = (o >> 2) & 1
    return ((1 - b) * c) | (((1 - c) * a) << 1) | (((1 - a) * b) << 2)


def label(x):
    return f"{x:03b}"[::-1]


def block(rows):
    vals = defaultdict(list)
    for row, bits in rows:

        def word(symbols, bits=bits):
            return sum(bits[c] << j for j, c in enumerate(symbols))

        arm = row["arm"]
        o, x, f = (word(symbols) for symbols in ("ABC", "XYZ", "DEF"))
        vals["response"].append((f == g(o)).mean())
        vals[f"response_{arm}"].append((f == g(o)).mean())
        if arm == 2:
            vals["cal_O"].append((o == row["seed"]).mean())
            vals["cal_F"].append((f == g(row["seed"])).mean())
            continue
        setting = row["choice"] if arm == 0 else x
        y = o ^ setting
        win = (y == g(setting)).mean()
        vals[f"outside_{arm}"].append((~np.isin(y, [0, 1, 2, 4])).mean())
        vals[f"same_{arm}"].append((y == f).mean())
        if arm == 0:
            key = "uniform" if setting in (0, 7) else "promised"
            vals[key].append(win)
            vals["static_" + label(setting)].append(win)
            vals["static_setting"].append((x == setting).mean())
        else:
            vals["fresh"].append(win)
            for a in "XYZ":
                vals["coin_" + a].append(bits[a].mean())
    require(len(rows) == 32 and len(vals["promised"]) == 12, "incomplete cyclic block")
    return {key: mean(v) for key, v in vals.items()}


def analyze(pubs):
    stats = block_estimates(pubs, block)
    q = stats["promised"]
    return {
        "controls_pass": bool(
            stats["static_setting"]["mean"] > 0.9
            and stats["response"]["mean"] > 0.65
            and stats["cal_O"]["mean"] > 0.75
            and max(abs(stats["coin_" + a]["mean"] - 0.5) for a in "XYZ") < 0.1
        ),
        "forward_flag": not q["lo"] <= 0.125 <= q["hi"]
        or abs(q["mean"] - 0.125) > 0.05,
        "stats": stats,
    }


def diagnosis_block(rows):
    scores = defaultdict(list)
    for row, bits in rows:

        def word(symbols, bits=bits):
            return sum(bits[c] << j for j, c in enumerate(symbols))

        o, x, f = (word(tag) for tag in ("ABC", "XYZ", "DEF"))
        y = o ^ x
        code, delay, invert = (row[k] for k in ("coding", "delay", "invert"))

        def outside(w):
            return (~np.isin(w, [0, 1, 2, 4])).mean()

        for k, w in (("early", y), ("late", f)):
            u = outside(w)
            scores[f"{k}_r{invert}"].append(u)
            scores[f"{k}_c{code}_d{delay}"].append(u)
            scores[f"{k}_c{code}_d{delay}_r{invert}"].append(u)
        scores["response"].append((f == (g(o) ^ (7 * invert))).mean())
        for j in range(3):
            scores[f"coin_{j}"].append(((x >> j) & 1).mean())
            scores[f"bit_{j}_c{code}_d{delay}"].append(((y >> j) & 1).mean())
    require(len(rows) == 64, "missing inversion cell")
    q = {k: mean(v) for k, v in scores.items()}
    for key in ("early", "late"):
        q[key + "_contrast"] = q[key + "_r1"] - q[key + "_r0"]
        for delay in (0, 1):
            q[f"{key}_coding_{delay}"] = (
                q[f"{key}_c1_d{delay}"] - q[f"{key}_c0_d{delay}"]
            )
        q[key + "_interaction"] = q[key + "_coding_1"] - q[key + "_coding_0"]
    q["mismatch"] = q["late_contrast"] - q["early_contrast"]
    return q


def diagnosis(pubs):
    stats = block_estimates(pubs, diagnosis_block)
    q = stats["early_contrast"]
    return {
        "stats": stats,
        "forward_flag": not q["lo"] <= 0 <= q["hi"] or abs(q["mean"]) > 0.05,
        "controls_pass": bool(
            stats["response"]["mean"] > 0.6
            and stats["late_contrast"]["mean"] > 0.6
            and max(abs(stats[f"coin_{j}"]["mean"] - 0.5) for j in range(3)) < 0.1
        ),
        "positive_delay_interaction": stats["early_interaction"]["lo"] > 0,
    }
