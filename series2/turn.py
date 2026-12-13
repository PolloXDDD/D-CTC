"""P27. Paired phase replication and a prospective late-rotation contrast."""

from collections import defaultdict
from statistics import mean

from scipy.stats import ttest_1samp

from dctc.evidence import block_estimates, require


def block(rows):
    scores = defaultdict(list)
    require(len(rows) == 64, "rotation block")
    for r, bits in rows:
        b, s, k, j = r["basis"], r["sign"], r["seed"], r["setting"]
        p, m, u, v = [bits[key] for key in "PMUV"]
        label = [0, 0, 0, 0, 60, 90, 120, 180][j]
        ok = (p == b) & (m == s)
        if not label:
            scores[f"original_seed_{k}"].append(float(ok.mean()))
        scores[f"W_{label}"].append(float(((p == b) * (2 * (m == s) - 1)).mean()))
        scores[f"L_{label}"].append(float(((p == b) * (2 * (v == s) - 1)).mean()))
        scores[f"B_{label}"].append(float((p == b).mean()))
        scores[f"valid_{label}"].append(float((u == (p ^ (m & (1 - v)))).mean()))
        scores[f"success_{label}"].append(float(ok.mean()))
    values = {k: mean(v) for k, v in scores.items()}
    values["repeat"] = values["original_seed_0"] - values["original_seed_1"]
    values["early"] = (values["W_0"] - values["W_180"]) / 2
    values["late"] = (values["L_0"] - values["L_180"]) / 2
    values["interior"] = (values["W_60"] - values["W_120"]) / 2
    return values


def analyze(pubs):
    stats = block_estimates(pubs, block)
    p = {
        k: float(ttest_1samp(stats[k]["blocks"], 0, alternative="greater").pvalue)
        for k in ("repeat", "early")
    }
    return {
        "primary_one_sided": p,
        "flags": {k: v <= 0.005 for k, v in p.items()},
        "controls_pass": stats["late"]["mean"] > 0.32
        and abs(stats["L_90"]["mean"]) < 0.12
        and all(v["mean"] > 0.85 for k, v in stats.items() if k.startswith("valid_")),
        "stats": stats,
    }
