"""Locked Fourier and conditional-channel tests for the P23 exchange."""

from math import cos, pi, sin, sqrt
from statistics import mean

from dctc.evidence import block_estimates, estimate, match, require


def block(rows):
    samples = {
        (r["k"], r["h"], r["seed"], r["arm"]): match(obs["R"], 0) for r, obs in rows
    }
    require(len(rows) == len(samples) == 96, "phase probe block")
    out = {}
    signed = []
    for j, label in enumerate(("X", "Z", "echo")):
        for k in range(8):
            out[f"{label}_{k}"] = mean(
                samples[k, h, s, j] for h in (-1, 1) for s in (-1, 1)
            )
        for order in (1, 3):
            out[f"{label}_sin_{order}"] = (
                sum(out[f"{label}_{k}"] * sin(order * k * pi / 4) for k in range(8)) / 4
            )
            out[f"{label}_cos_{order}"] = (
                sum(out[f"{label}_{k}"] * cos(order * k * pi / 4) for k in range(8)) / 4
            )
    for h in (-1, 1):
        for s in (-1, 1):
            y = [samples[k, h, s, 0] for k in range(8)]
            out[f"harmonic_{h}_{s}"] = (
                sum(v * sin(3 * k * pi / 4) for k, v in enumerate(y)) / 4
            )
            signed.append(
                -h * s * sum(v * cos(k * pi / 4) for k, v in enumerate(y)) / 4
            )
    out["phase_control"] = mean(signed)
    return out


def filter_bound(stats):
    indices = (0, 2, 4, 6, 1, 5)
    limits = {i: estimate(stats[f"X_{i}"]["blocks"], 1 - 0.01 / 6) for i in indices}

    def bound(i, j):
        return max(abs(limits[k][key]) for k in (i, j) for key in ("lo", "hi"))

    lhs = min(-limits[1]["hi"], limits[5]["lo"])
    rhs = (bound(0, 4) + bound(2, 6)) / sqrt(2)
    data = [stats[f"X_{i}"]["mean"] for i in range(8)]
    score = min(-data[1], data[5]) - (
        max(abs(data[0]), abs(data[4])) + max(abs(data[2]), abs(data[6]))
    ) / sqrt(2)
    return {
        "lower_lhs": lhs,
        "upper_rhs": rhs,
        "lower_margin": lhs - rhs,
        "point_margin": score,
        "margin_resolved": lhs > rhs,
    }


def analyze(pubs):
    stats = block_estimates(pubs, block)
    p = stats["X_sin_3"]
    return {
        "controls_pass": stats["phase_control"]["mean"] > 0.7
        and stats["echo_sin_1"]["mean"] > 0.65
        and abs(stats["echo_sin_3"]["mean"]) < 0.1,
        "forward_flag": abs(p["mean"]) > 0.05 or not p["lo"] <= 0 <= p["hi"],
        "closure_in_interval": p["lo"] <= -0.25 <= p["hi"],
        "filter": filter_bound(stats),
        "stats": stats,
    }
