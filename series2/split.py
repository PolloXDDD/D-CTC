"""Raw paired-emission witnesses. Never synthesize a state or edit a shot."""

from itertools import product
from math import sqrt
from statistics import mean

from dctc.evidence import block_estimates, match, require

K = 1 / sqrt(2)
AXES = "XYZ"


def target(s, axis):
    """One-port expectation for an isolated split of a signed Pauli eigenstate."""
    inp = (-1) ** (s % 2) if s // 2 == (axis + 1) % 3 else 0
    return inp * K if axis < 2 else (1 + inp) / 2


def block(rows):
    stats = {}
    w = []
    signed = {"X": [], "Y": [], "Z": []}
    values = {}
    for r, obs in rows:
        arm, s, h, a = (r[k] for k in ("arm", "s", "h", "a"))
        u, v = obs["U"], obs["V"]
        m, n = match(u, 0), match(v, 0)
        values[arm, s, h, a] = m, n
        name = f"{s}_{h}_{AXES[a]}"
        if arm == 0:
            stats["E_" + name] = m
            stats["F_" + name] = n
            residual = m - (n * K if a < 2 else (1 + n) / 2)
            stats["R_" + name] = residual
            signed[AXES[a]].append(residual * (h if a < 2 else 1))
        elif arm == 1:
            stats["difference_" + name] = m - n
            stats["direct_C_" + name] = m
            stats["direct_F_" + name] = n
        else:
            for label, x in (("carrier", m), ("probe", n)):
                stats[f"error_{arm}_{s}_{AXES[a]}_{label}"] = x - target(s, a)
            if s == 1:
                stats[f"correlation_{arm}_{AXES[a]}"] = match(u, v)
    require(len(values) == 60, "incomplete emission block")
    for s, h in product((0, 1), (-1, 1)):
        score = h * stats[f"R_{s}_{h}_Y"] + stats[f"R_{s}_{h}_Z"]
        stats[f"W_{s}_{h}"] = score
        w.append(score)
    for a, group in signed.items():
        stats["signed_R_" + a] = mean(group)
    stats["W"] = mean(w)
    stats["direct_drop"] = mean(
        h * (values[1, 0, h, 1][1] - values[1, 1, h, 1][1]) for h in (-1, 1)
    )
    for arm in (2, 3):
        x, y, z = (stats[f"correlation_{arm}_{a}"] for a in AXES)
        stats[f"bell_{arm}"] = (1 + x + y - z) / 4
    return stats


def analyze(pubs):
    stats = block_estimates(pubs, block)
    w = stats["W"]
    err = max(abs(v["mean"]) for k, v in stats.items() if k.startswith("error_"))
    diff = max(abs(v["mean"]) for k, v in stats.items() if k.startswith("difference_"))
    gap = max(w["lo"], -w["hi"], 0)
    return {
        "controls_pass": min(stats[f"bell_{arm}"]["mean"] for arm in (2, 3)) > 0.8
        and err < 0.15
        and diff < 0.15
        and stats["direct_drop"]["mean"] > 0.4,
        "max_isolated_component_error": err,
        "max_receiver_difference": diff,
        "forward_flag": not w["lo"] <= -0.5 <= w["hi"] or abs(w["mean"] + 0.5) > 0.05,
        "zero_excluded": gap > 0,
        "ideal_probe_distance_floor_99": gap / sqrt(3),
        "systematic_break_even": gap / (2.5 + K),
        "stats": stats,
    }
