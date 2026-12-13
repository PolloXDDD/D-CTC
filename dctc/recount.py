"""Second, standard-library-only reconstruction, independent of Qiskit and SciPy.

Read the public counts table, match every cell against the raw files, and
recompute all block primary estimates with rational arithmetic. Use --git
to also check historical plan and early-data objects in a complete clone.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def document(p):
    return json.loads(p.read_bytes())


def check_history(sha, path):
    require(re.fullmatch("[0-9a-f]{40}", sha), "invalid commit")
    obj = f"{sha}:{path.relative_to(ROOT).as_posix()}"
    historical = subprocess.check_output(["git", "cat-file", "blob", obj], cwd=ROOT)
    require(historical == path.read_bytes(), f"file changed since {sha} in {path.name}")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", sha, "HEAD"], cwd=ROOT, check=True
    )


def read_archive(job, rows, history):
    name = job["run"]
    folder = R / name
    manifest = document(folder / "manifest.json")
    ordered = manifest["bits_low_to_high"][::-1]
    raw = folder / "shots.jsonl"
    require(
        hashlib.sha256(raw.read_bytes()).hexdigest() == job["sha256"],
        "raw digest mismatch",
    )
    require(
        len(manifest["schedule"]) == int(job["circuit_instances"]),
        "wrong circuit count",
    )
    if history:
        (plan,) = (ROOT / "protocols").glob(f"{name[1:3]}-*.md")
        check_history(job["plan_commit"], plan)
    n = 0
    batches = groupby(rows, lambda row: int(row["pub"]))
    with raw.open() as file:
        for i, (setting, (pub, batch), raw_line) in enumerate(
            zip(manifest["schedule"], batches, file, strict=True)
        ):
            item = json.loads(raw_line)
            require(i == pub == item["pub"], "nonconsecutive or reordered PUB")
            remaining = Counter(item["bitstrings"])
            require(remaining.total() == manifest["shots_per_pub"], "short PUB")
            for cell in batch:
                require(cell["register_high_to_low"] == ordered, "bit order mismatch")
                settings = {key: int(cell[key]) for key in setting}
                require(settings == setting, "setting mismatch")
                bits = format(int(cell["outcome_decimal"]), f"0{len(ordered)}b")
                count = int(cell["count"])
                require(count > 0 and remaining.pop(bits, 0) == count, "bad count")
                n += count
                yield setting, dict(zip(ordered, map(int, bits), strict=True)), count
            require(not remaining, "unaccounted outcomes")
    require(n == int(job["shots"]), "run denominator mismatch")


def contribution(protocol, s, bits):
    """Return a cell name and the observable. Selection depends only on settings."""
    k = s.get("k")
    arm = s.get("arm")
    if protocol == "p01":
        return 0, (-1) ** (bits["A"] ^ s["b"] ^ s["r"])
    if protocol == "p02" and k in (0, 1, 4):
        return k, bits["A"]
    if protocol == "p03" and arm == 0:
        return 0, int(bits["Y"] == s["j"])
    if protocol == "p04" and k == 4 and arm in (1, 3):
        return arm, bits["F"]
    if protocol == "p05" and arm == 0 and k in (0, 2, 4):
        return k, bits["Y"]
    if protocol == "p07" and arm == 0 and s["basis"] == 0:
        return s["b"], bits["A"]
    if protocol == "p08" and k in (1, 3):
        return (k, s["cut"]), bits["A"] ^ s["mask"]
    if protocol == "p09" and arm == 0 and k > 0:
        return 0, (-1) ** (bits["M"] ^ s["b"])
    if protocol == "p10" and s["order"] == 0 and not s["axis"] and k in (1, 3):
        return 0, s["h"] * (-1) ** bits["M"]
    if protocol == "p11" and k == 1:
        return 0, (-1) ** (bits["M"] ^ s["b"])
    return None


# Equal numbers of shots across the settings collapsed into a given cell.
# The P04 delay effect is a diagnostic, not a primary test.
CONTRASTS = {
    "p01": ("A_vs_w", {0: 1}),
    "p02": ("D_A", {0: Fraction(-3, 4), 1: 1, 4: Fraction(-1, 4)}),
    "p03": ("accuracy_Z", {0: 1}),
    "p04": ("source_delayed_minus_fixed", {3: 1, 1: -1}),
    "p05": ("H", {0: Fraction(-1, 2), 2: 1, 4: Fraction(-1, 2)}),
    "p07": ("T", {1: 1, 0: -1}),
    "p08": ("delta_A", {(3, 0): 1, (1, 0): -1, (3, 1): -1, (1, 1): 1}),
    "p09": ("A_positive", {0: 1}),
    "p10": ("weak_X", {0: 1}),
    "p11": ("A_1", {0: 1}),
}


def ordinary(name, data):
    protocol = name[:3]
    quantity, coefficients = CONTRASTS[protocol]
    sums, trials = defaultdict(Counter), defaultdict(Counter)
    for s, bits, count in data:
        included = contribution(protocol, s, bits)
        if included is None:
            continue
        cell, y = included
        sums[s["block"]][cell] += count * y
        trials[s["block"]][cell] += count
    computed = []
    for block in sorted(trials):
        denom = trials[block]
        require(
            denom.keys() == coefficients.keys() and len(set(denom.values())) == 1,
            "imbalanced cells",
        )
        computed.append(
            sum(coefficients[j] * Fraction(sums[block][j], denom[j]) for j in denom)
        )
    reference = document(R / name / "analysis.json")["stats"][quantity]
    for exact, archived in zip(computed, reference["blocks"], strict=True):
        require(abs(exact - archived) < 1e-12, f"{name} block disagreement")
    result = mean(computed)
    require(abs(result - reference["mean"]) < 1e-12, f"{name} mean disagreement")
    return quantity, result


def paired(name, data, challenge):
    submitted = bytes.fromhex(challenge["beacon"]["randomness"])
    right, trials = 0, 0
    for s, bits, count in data:
        byte = submitted[s["slot"]]
        if name == "p06-late":
            require(s["word"] == byte, "different challenge")
        word = int("".join(str(bits[c]) for c in "ABCDEFGH"), 2)
        right += (8 - (word ^ byte).bit_count()) * count
        trials += 8 * count
    require(trials == 16384, "challenge denominator")
    record = document(R / "p06-temporal.json")
    if name == "p06-early":
        require(right == record["early_matches"], "early matches differ")
    else:
        require(right / trials == record["late_write_accuracy"], "late matches differ")
    return (
        "signed_alignment" if name == "p06-early" else "late_signed_alignment",
        Fraction(2 * right - trials, trials),
    )


def verify(history=False):
    with (R / "jobs.csv").open() as f:
        jobs = list(csv.DictReader(f))
    require(len({row["job_id"] for row in jobs}) == len(jobs) == 14, "job IDs")
    challenge = document(R / "p06-challenge.json")
    pulse = challenge["beacon"]
    require(
        hashlib.sha256(bytes.fromhex(pulse["signature"])).hexdigest()
        == pulse["randomness"],
        "signature digest",
    )
    require(
        hashlib.sha256((R / "p06-early/shots.jsonl").read_bytes()).hexdigest()
        == challenge["early_sha256"],
        "challenge refers to other data",
    )
    if history:
        check_history(challenge["github_push"]["after"], R / "p06-early/shots.jsonl")
    output = {}
    with (R / "counts.csv").open() as f:
        by_run = groupby(csv.DictReader(f), lambda r: r["run"])
        for job, (name, rows) in zip(jobs, by_run, strict=True):
            require(
                name == job["run"] and re.fullmatch("p[0-9]{2}r?-[a-z]+", name),
                "run mismatch",
            )
            require(
                datetime.fromisoformat(job["plan_pushed_utc"])
                < datetime.fromisoformat(job["submitted_utc"]),
                "late plan",
            )
            data = read_archive(job, rows, history)
            output[name] = (
                paired(name, data, challenge)
                if name.startswith("p06")
                else ordinary(name, data)
            )
    expected = set(output) - {"p06-late", "p04-kingston"}
    with (R / "sensitivity.csv").open() as f:
        for row in csv.DictReader(f):
            name = "p06-early" if row["run"] == "p06-paired" else row["run"]
            require(name in expected, "unexpected or repeated summary row")
            expected.remove(name)
            stat, value = output[name]
            require(
                stat == row["quantity"] and abs(value - float(row["measured"])) < 1e-12,
                "summary disagreement",
            )
    require(not expected, "missing summary rows")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--git",
        action="store_true",
        help="check archived plans and P06 against Git objects",
    )
    args = parser.parse_args()
    for name, (quantity, value) in verify(args.git).items():
        print(f"{name:16} {quantity:28} {value!s:>15}   {float(value):+.8f}")
    print("Raw files, count table, block estimates and summary agree.")
    print("For cryptographic BLS verification run python -m dctc.temporal.")
