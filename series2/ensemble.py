"""Equal-mixture test using joint measurements after a partial or full exchange."""

from collections import defaultdict
from statistics import mean

from dctc.evidence import block_estimates, match, require

ARM = ("identity", "half", "full", "echo", "phase")
KIND = ("product", "bell")


def block(rows):
    terms = defaultdict(list)
    seen = set()
    for row, bits in rows:
        kind, b, s, a, j = (row[key] for key in ("kind", "tag", "seed", "axis", "arm"))
        seen.add((kind, b, s, a, j))
        axis = "XYZ"[a]
        mode = KIND[kind]
        arm = ARM[j]
        sign = (-1) ** b
        correlation = match(bits["E"], bits["R"])
        if arm == "phase":
            terms[f"phase_{mode}"].append(sign * correlation)
            continue
        terms[f"{arm}_{mode}"].append(correlation)
        terms[f"{arm}_{mode}_{axis}"].append(correlation)
        terms[f"{arm}_seed"].append((-1) ** s * match(bits["R"], 0))
        if not kind:
            terms[f"{arm}_tag_R"].append(sign * match(bits["R"], 0))
            terms[f"{arm}_tag_E"].append(sign * match(bits["E"], 0))
    require(len(rows) == len(seen) == 120, "incomplete ensemble block")
    out = {k: mean(v) for k, v in terms.items()}
    for arm in ARM[:4]:
        for suffix in ("", "_X", "_Y", "_Z"):
            out[f"{arm}_gap{suffix}"] = (
                out[f"{arm}_product{suffix}"] - out[f"{arm}_bell{suffix}"]
            )
    out["half_vs_full"] = out["half_gap"] - 0.5 * out["full_gap"]
    out["full_minus_identity"] = out["full_gap"] - out["identity_gap"]
    out["bell_fidelity_floor"] = 0.5 * (out["identity_bell"] + out["phase_bell"])
    return out


def analyze(pubs):
    stats = block_estimates(pubs, block)
    g = stats["full_gap"]
    controls = {
        "initial_product": stats["identity_product"]["mean"] > 0.8,
        "initial_bell": stats["bell_fidelity_floor"]["mean"] > 0.8,
        "product_no_phase": abs(stats["phase_product"]["mean"]) < 0.1,
        "echo_restored": min(stats[k]["mean"] for k in ("echo_product", "echo_bell"))
        > 0.65,
        "initial_gap": abs(stats["identity_gap"]["mean"]) < 0.10,
        "seed_reached_output": stats["full_seed"]["mean"] > 0.35,
    }
    return {
        "controls": controls,
        "controls_pass": all(controls.values()),
        "forward_flag": abs(g["mean"]) > 0.05 or not g["lo"] <= 0 <= g["hi"],
        "full_branch_prediction_in_interval": g["lo"] <= 1 <= g["hi"],
        "stats": stats,
    }
