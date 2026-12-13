"""Predefined single-copy label scores for P26, without selecting any shot."""

from collections import defaultdict

import numpy as np

from dctc.evidence import block_estimates, require


def score(rows):
    out = defaultdict(list)
    require(len(rows) == 24, "discrimination block size")
    for row, bits in rows:
        b, s = row["basis"], row["sign"]
        p, m, u, v = [bits[k] for k in "PMUV"]
        hit = (p == b) & (m == s)
        if row["arm"]:
            out["reference"].append(hit.mean())
            out["ref_match_contrast"].append(
                ((row["seed"] == b) * (2 * (m == s) - 1)).mean()
            )
        else:
            late = (u == b) & (v == s)
            out["input_label"].append(hit.mean())
            out["output_label"].append(late.mean())
            out["change"].append((1.0 * late - 1.0 * hit).mean())
            out["increment_valid"].append((u == (p ^ (m & (1 - v)))).mean())
            out["basis_contrast"].append(((p == b) * (2 * (v == s) - 1)).mean())
            out["advanced"].append(((2 * u + v - 2 * p - m) % 4 == 1).mean())
            out[f"early_{b}{s}"].append(hit.mean())
            out[f"late_{b}{s}"].append(late.mean())
            out[f"seed_{row['seed']}"].append(hit.mean())
    return {k: float(np.mean(samples)) for k, samples in out.items()}


def analyze(pubs):
    stats = block_estimates(pubs, score)
    s = stats["input_label"]
    return {
        "controls_pass": stats["increment_valid"]["mean"] > 0.85
        and stats["basis_contrast"]["mean"] > 0.30
        and 0.40 < stats["reference"]["mean"] < 0.55
        and stats["ref_match_contrast"]["mean"] > 0.36,
        "forward_flag": not s["lo"] <= 0.25 <= s["hi"] or abs(s["mean"] - 0.25) > 0.04,
        "exceeds_ideal_filter": s["lo"] > 0.50,
        "contains_full_boundary": s["lo"] <= 1 <= s["hi"],
        "stats": stats,
    }
