"""Decode, verify, and summarize the provider's per-shot classical records."""

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import t

from .designs import get_design


def require(test, message):
    if not test:
        raise ValueError(message)


def read_run(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    receipt = json.loads((folder / "receipt.json").read_text())
    job = json.loads((folder / "job.json").read_text())
    data = (folder / "shots.jsonl").read_bytes()
    d = get_design(manifest["protocol"])
    require(receipt["status"] == "DONE", "unfinished job")
    require(receipt["job_id"] == job["job_id"], "unexpected job identifier")
    require(receipt["backend"] == manifest["backend"] == d.backend, "backend mismatch")
    require(
        hashlib.sha256(data).hexdigest() == receipt["sha256_shots"], "digest mismatch"
    )
    require(manifest["bits_low_to_high"] == d.bits, "bit order mismatch")
    require(manifest["schedule"] == list(d.schedule()), "schedule mismatch")
    require(receipt["shots"] == len(manifest["schedule"]) * d.shots, "count mismatch")
    pubs = []
    for i, (row, line) in enumerate(
        zip(manifest["schedule"], data.splitlines(), strict=True)
    ):
        record = json.loads(line)
        strings = record["bitstrings"]
        require(record["pub"] == i and len(strings) == d.shots, "invalid PUB")
        require(
            all(len(s) == len(d.bits) and set(s) <= {"0", "1"} for s in strings),
            "invalid bits",
        )
        # Qiskit displays the most significant bit on the left.
        arr = np.asarray([list(s[::-1]) for s in strings], dtype=np.int8).T
        pubs.append((row, dict(zip(d.bits, arr, strict=True))))
    return pubs


def estimate(xs, level=0.99):
    """Student interval for a collection of block contrasts, not individual shots."""
    xs = np.array(xs, dtype=float)
    require(len(xs) >= 2 and np.isfinite(xs).all(), "invalid block sample")
    value = float(xs.mean())
    margin = float(
        t.ppf((1 + level) / 2, len(xs) - 1) * xs.std(ddof=1) / np.sqrt(len(xs))
    )
    return {
        "mean": value,
        "lo": value - margin,
        "hi": value + margin,
        "blocks": xs.tolist(),
    }


def match(x, y):
    return 2.0 * (x == y).mean() - 1.0


def p01(pubs):
    blocks = defaultdict(lambda: defaultdict(list))
    grouped = defaultdict(Counter)
    for row, bits in pubs:
        s, b, r = row["s"], row["b"], row["r"]
        a, f = bits["A"], bits["F"]
        selected, other = (bits["R"], bits["L"]) if r else (bits["L"], bits["R"])
        w = b ^ r
        scores = {
            "A_vs_w": match(a, w),
            "A_vs_s": match(a, s),
            "F_vs_w": match(f, w),
            "selected_vs_A": match(selected, a),
            "other_vs_complement": match(other, 1 - w),
        }
        for label, val in scores.items():
            blocks[label][row["block"]].append(val)
        grouped[f"s={s},w={w}"].update(
            shots=len(a), early_one=int(a.sum()), final_one=int(f.sum())
        )
    stats = {
        label: estimate([np.mean(s[k]) for k in sorted(s)])
        for label, s in blocks.items()
    }
    primary = stats["A_vs_w"]
    return {
        "stats": stats,
        "counts": dict(grouped),
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": min(stats[k]["mean"] for k in ["A_vs_s", "F_vs_w"]) > 0.8,
    }


def block_estimates(pubs, score):
    by_block = defaultdict(list)
    for row, bits in pubs:
        by_block[row["block"]].append((row, bits))
    groups = [score(by_block[i]) for i in sorted(by_block)]
    require(
        all(group.keys() == groups[0].keys() for group in groups), "incomplete block"
    )
    return {key: estimate([g[key] for g in groups]) for key in groups[0]}


def p02_block(rows):
    stats = {}
    for label in ("A", "F"):
        for k in range(5):
            stats[f"{label}_{k}"] = np.mean(
                [bits[label].mean() for row, bits in rows if row["k"] == k]
            )
        stats[f"D_{label}"] = (
            stats[f"{label}_1"]
            - 0.75 * stats[f"{label}_0"]
            - 0.25 * stats[f"{label}_4"]
        )
        stats[f"delta_{label}"] = stats[f"{label}_4"] - stats[f"{label}_0"]
    for s in (0, 1):
        means = [
            np.mean(
                [
                    bits["F"].mean()
                    for row, bits in rows
                    if row["k"] == k and row["s"] == s
                ]
            )
            for k in (0, 4)
        ]
        stats[f"delta_F_s{s}"] = means[1] - means[0]
    stats["A_vs_s"] = np.mean([match(bits["A"], row["s"]) for row, bits in rows])
    stats["stationary_gap_at_quarter"] = stats["F_1"] - stats["A_1"]
    return stats


def p02(pubs):
    stats = block_estimates(pubs, p02_block)
    primary = stats["D_A"]
    return {
        "stats": stats,
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": stats["delta_F_s0"]["mean"] > 0.8
        and abs(stats["delta_F_s1"]["mean"]) < 0.1,
    }


def p03_block(rows):
    by_arm = defaultdict(list)
    for row, bits in rows:
        y = bits["Y"]
        if row["arm"] == 1:
            by_arm["fringe_X"].append(row["sign"] * match(y, row["seed"]))
        else:
            by_arm["accuracy_Z" if row["arm"] == 0 else "reference"].append(
                (y == row["j"]).mean()
            )
    return {k: np.mean(by_arm[k]) for k in ("accuracy_Z", "fringe_X", "reference")}


def p03(pubs):
    stats = block_estimates(pubs, p03_block)
    primary = stats["accuracy_Z"]
    h = (1 + 1 / np.sqrt(2)) / 2
    return {
        "stats": stats,
        "Helstrom": float(h),
        "above_ideal_bound": bool(primary["lo"] > h),
        "screen_flag": abs(primary["mean"] - 0.5) > 0.05
        or primary["lo"] > 0.5
        or primary["hi"] < 0.5,
        "controls_pass": stats["fringe_X"]["mean"] > 0.45
        and stats["reference"]["mean"] > 0.75,
    }


def p04_block(rows):
    scores = defaultdict(list)
    for r, b in rows:
        s, arm, k = r["s"], r["arm"], r["k"]
        source = b["L" if s == 0 else "R"]
        src, old = (b["F"], source) if arm else (source, b["F"])
        if k == 4:
            scores[f"source_{arm}"].append(src.mean())
            scores[f"source_{arm}_s{s}"].append(src.mean())
        if s == 1:
            scores[f"old_{arm}"].append(old.mean())
        if arm == 2:
            scores[f"A_k{k}"].append(b["A"].mean())
    stats = {label: np.mean(values) for label, values in scores.items()}
    for port in ("source", "old"):
        for label, i, j in (
            ("dynamic_minus_fixed", 2, 1),
            ("fixed_minus_open", 1, 0),
            ("delayed_minus_fixed", 3, 1),
        ):
            stats[f"{port}_{label}"] = stats[f"{port}_{i}"] - stats[f"{port}_{j}"]
    stats["early_delta"] = stats["A_k4"] - stats["A_k0"]
    return stats


def p04(pubs):
    return {"stats": block_estimates(pubs, p04_block)}


def p05_block(rows):
    scores = defaultdict(list)
    cells = {}
    for r, b in rows:
        k, h, s, arm = r["k"], r["sign"], r["seed"], r["arm"]
        y, e = b["Y"], b["E"]
        if arm == 0:
            cells[k, h, s] = y.mean()
            scores[f"Y_{k}"].append(y.mean())
            scores[f"E_{k}"].append(e.mean())
        elif arm == 1:
            scores["permutation"].append((y == (e ^ s)).mean())
        elif arm == 2:
            scores["ZZ"].append(match(y, e))
        elif arm == 3:
            scores["XX_aligned"].append(h * match(y, e))
    stats = {k: np.mean(v) for k, v in scores.items()}
    stats["Bell_lower_bound"] = (stats["ZZ"] + stats["XX_aligned"]) / 2
    stats["H"] = stats["Y_2"] - (stats["Y_0"] + stats["Y_4"]) / 2
    stats["E_span"] = stats["E_4"] - stats["E_0"]
    for h in (-1, 1):
        for s in range(2):
            for k in (0, 4):
                stats[f"filter_h{h}_s{s}_k{k}"] = cells[2, h, s] - cells[k, h, s]
    return stats


def p05(pubs):
    stats = block_estimates(pubs, p05_block)
    for k, v in stats.items():
        if k.startswith("filter_"):
            stats[k] = estimate(v["blocks"], level=0.99875)
    primary = stats["H"]
    return {
        "stats": stats,
        "filter_all_eight_positive": all(
            v["lo"] > 0 for k, v in stats.items() if k.startswith("filter_")
        ),
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": stats["Bell_lower_bound"]["mean"] > 0.5
        and stats["permutation"]["mean"] > 0.9
        and stats["E_span"]["mean"] > 0.9,
    }


def p07_block(rows):
    scores = defaultdict(list)
    for r, obs in rows:
        s, b, basis, loss, arm = (r[k] for k in ("s", "b", "basis", "loss", "arm"))
        a, u, v, f, d = (obs[k] for k in "AUVFD")
        if arm == 0:
            scores["A_vs_s"].append(match(a, s))
            if basis == 0:
                scores[f"A_loss{loss}_b{b}"].append(a.mean())
                scores["parity"].append(((f ^ d) == (s ^ b)).mean())
                if s ^ b:
                    scores[f"survival_{loss}"].append(f.mean())
                    scores[f"drain_{loss}"].append(d.mean())
            else:
                scores[f"A_loss{loss}_X"].append(a.mean())
        elif arm == 1:
            scores["physical"].append((f == b).mean())
            scores[f"physical_basis{basis}"].append((f == b).mean())
        else:
            scores["uncorrected"].append((f == b).mean())
            flip = (v, u, u ^ v)[basis]
            scores["decoded"].append(((f ^ flip) == b).mean())
            scores[f"decoded_basis{basis}"].append(((f ^ flip) == b).mean())
    stats = {label: np.mean(values) for label, values in scores.items()}
    for loss in (1, 2):
        stats[f"delta_{loss}"] = stats[f"A_loss{loss}_b1"] - stats[f"A_loss{loss}_b0"]
    stats["T"] = (stats["delta_1"] + stats["delta_2"]) / 2
    stats["survival_drop"] = stats["survival_1"] - stats["survival_2"]
    stats["physical_minus_decoded"] = stats["physical"] - stats["decoded"]
    return stats


def p07(pubs):
    stats = block_estimates(pubs, p07_block)
    primary = stats["T"]
    return {
        "stats": stats,
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": stats["parity"]["mean"] > 0.8
        and stats["survival_drop"]["mean"] > 0.1
        and min(stats[k]["mean"] for k in ["physical", "decoded"]) > 0.75
        and abs(stats["uncorrected"]["mean"] - 0.5) < 0.1,
    }


def p08_block(rows):
    scores = defaultdict(list)
    for row, obs in rows:
        k, mask, cut = (row[key] for key in ("k", "mask", "cut"))
        a, b, u, f, l = (obs[key] for key in "ABUFL")
        scores[f"B_{k}"].append(b.mean())
        scores[f"U_{k}"].append(u.mean())
        scores["write"].append((f == ((u if cut else b) ^ mask)).mean())
        scores["vacated"].append((l == a).mean())
        for key, x in (("A", a), ("F", f)):
            scores[f"{key}_k{k}_cut{cut}"].append((x ^ mask).mean())
            if k == 2:
                scores[f"match_{key}_cut{cut}"].append(match(x, b ^ mask))
    stats = {label: np.mean(values) for label, values in scores.items()}
    for key in ("A", "F"):
        stats[f"delta_{key}"] = (stats[f"{key}_k3_cut0"] - stats[f"{key}_k1_cut0"]) - (
            stats[f"{key}_k3_cut1"] - stats[f"{key}_k1_cut1"]
        )
        stats[f"K_{key}"] = stats[f"match_{key}_cut0"] - stats[f"match_{key}_cut1"]
    return stats


def p08(pubs):
    stats = block_estimates(pubs, p08_block)
    flags = {
        label: abs(stats[label]["mean"]) > 0.05
        or stats[label]["lo"] > 0
        or stats[label]["hi"] < 0
        for label in ("delta_A", "K_A")
    }
    return {
        "stats": stats,
        "screen_flags": flags,
        "controls_pass": stats["delta_F"]["mean"] > 0.35
        and stats["K_F"]["mean"] > 0.75
        and stats["write"]["mean"] > 0.9
        and stats["vacated"]["mean"] > 0.8,
    }


def p09_block(rows):
    scores = defaultdict(list)
    for row, obs in rows:
        k, b, s, arm = (row[key] for key in ("k", "b", "s", "arm"))
        m, v = obs["M"], obs["V"]
        if arm == 0:
            scores[f"A_{k}"].append(match(m, b))
            scores[f"Q_{k}"].append(2 * (v != b).mean())
        else:
            label = "J" if arm == 1 else "echo"
            scores[f"{label}_{k}"].append(match(m ^ v, s))
    stats = {label: np.mean(values) for label, values in scores.items()}
    stats["A_positive"] = np.mean([stats[f"A_{k}"] for k in (1, 2, 4, 8)])
    stats["Q_span"] = stats["Q_8"] - stats["Q_0"]
    stats["echo_gain"] = stats["echo_8"] - stats["J_8"]
    return stats


def p09(pubs):
    stats = block_estimates(pubs, p09_block)
    primary = stats["A_positive"]
    return {
        "stats": stats,
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": stats["Q_span"]["mean"] > 0.65
        and stats["echo_gain"]["mean"] > 0.55,
    }


def p10_block(rows):
    scores = defaultdict(list)
    for row, obs in rows:
        h, axis, k, order = (row[key] for key in ("h", "axis", "k", "order"))
        m, v = obs["M"], obs["V"]
        key = "Z" if axis else "X"
        scores[f"arm{order}_{key}_{k}"].append((1 if axis else h) * match(m, 0))
        if order == 2:
            scores["signed_final_X"].append(h * match(v, 0))
        else:
            scores["drain"].append(v.mean())
    stats = {label: np.mean(vals) for label, vals in scores.items()}
    stats["weak_X"] = (stats["arm0_X_1"] + stats["arm0_X_3"]) / 2
    return stats


def p10(pubs):
    stats = block_estimates(pubs, p10_block)
    primary = stats["weak_X"]
    return {
        "stats": stats,
        "screen_flag": abs(primary["mean"]) > 0.05
        or primary["lo"] > 0
        or primary["hi"] < 0,
        "controls_pass": stats["arm1_X_6"]["mean"] > 0.55
        and stats["arm1_X_1"]["mean"] > 0.08
        and stats["signed_final_X"]["mean"] > 0.55,
    }


def p11_block(rows):
    scores = defaultdict(list)
    for row, obs in rows:
        k, b = row["k"], row["b"]
        scores[f"A_{k}"].append(match(obs["M"], b))
        scores[f"Q_{k}"].append(2 * (obs["V"] != b).mean())
    stats = {k: np.mean(vals) for k, vals in scores.items()}
    for k in ("A", "Q"):
        stats[f"{k}_difference"] = stats[f"{k}_1"] - stats[f"{k}_0"]
    return stats


def p11(pubs):
    stats = block_estimates(pubs, p11_block)
    return {
        "stats": stats,
        "positive_primary": stats["A_1"]["lo"] > 0,
        "positive_angle_difference": stats["A_difference"]["lo"] > 0,
        "controls_pass": stats["Q_difference"]["lo"] > 0,
    }
