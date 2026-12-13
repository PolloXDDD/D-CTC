"""Prospective P21 location diagnostic using crossed input and final labels."""

from collections import defaultdict
from statistics import mean

from dctc.evidence import block_estimates, match, require


def block(rows):
    raw = defaultdict(list)
    seen = set()
    for row, obs in rows:
        b, t, c, s, r, d = (
            row[k] for k in ("stored", "target", "copy", "seed", "route", "delay")
        )
        seen.add((b, t, c, s, r, d))
        err = float((obs["E"] != t).mean())
        for arm in [f"route{r}_copy{c}", f"route{r}"] + (["direct"] if r != 2 else []):
            raw[f"{arm}_d{d}_{b}{t}"].append(err)
        if r == 1:
            raw[f"seed_d{d}"].append((-1) ** s * match(obs["R"], 0))
        else:
            raw[f"companion_r{r}_d{d}"].append(match(obs["R"], b))
        raw[f"R_target_t{t}"].append(match(obs["R"], 0))
    require(len(rows) == len(seen) == 96, "incomplete label crossing")
    out = {k: mean(v) for k, v in raw.items()}
    groups = (
        ["direct"]
        + [f"route{r}" for r in range(3)]
        + [f"route{r}_copy{c}" for r in range(3) for c in (0, 1)]
    )
    for arm in groups:
        for d in range(2):
            key = f"{arm}_d{d}"
            a, b, c, e = [out[key + "_" + q] for q in ("00", "01", "10", "11")]
            out[key + "_inverted"] = c - b
            out[key + "_plain"] = e - a
            out[key + "_storage"] = (c + e - a - b) / 2
            out[key + "_detector"] = (b + e - a - c) / 2
        for k in ("storage", "detector"):
            out[f"{arm}_delay_{k}"] = out[f"{arm}_d1_{k}"] - out[f"{arm}_d0_{k}"]
    out["R_target_effect"] = out["R_target_t1"] - out["R_target_t0"]
    return out


def analyze(pubs):
    stats = block_estimates(pubs, block)
    p = stats["direct_d0_inverted"]
    replicated = stats["direct_d0_plain"]["lo"] > 0.05
    controls = (
        stats["companion_r0_d0"]["mean"] > 0.80
        and stats["companion_r2_d0"]["mean"] > 0.60
        and stats["seed_d0"]["mean"] > 0.35
    )
    favored = "inconclusive"
    if replicated and controls:
        if p["hi"] < 0:
            favored = "final_label"
        elif p["lo"] > 0:
            favored = "stored_label"
    return {
        "original_scale_repeated": replicated,
        "controls_pass": controls,
        "favored": favored,
        "stats": stats,
    }
