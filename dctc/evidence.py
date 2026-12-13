"""Decode, verify, and summarize the provider's per-shot classical records."""

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import t

from .designs import DESIGNS


def require(test, message):
    if not test:
        raise ValueError(message)


def read_run(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    receipt = json.loads((folder / "receipt.json").read_text())
    job = json.loads((folder / "job.json").read_text())
    data = (folder / "shots.jsonl").read_bytes()
    d = DESIGNS[manifest["protocol"]]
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
