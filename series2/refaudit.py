"""P20 post-acquisition audit of a reference that should retain a known label."""

import json
from collections import defaultdict
from statistics import mean

from dctc.evidence import estimate, read_run

from .jobs import DATA


def compute(name):
    rows = read_run(DATA / name)
    tally = defaultdict(list)
    output = {}
    for r, v in rows:
        if r["kind"] != 0 or r["arm"] == 4:
            continue
        wrong = v["E"] != r["tag"]
        tally[r["block"], r["arm"], r["tag"]].append((int(wrong.sum()), len(wrong)))
    rates = {}
    for label in (0, 1):
        total = errors = 0
        arms = []
        for arm in range(4):
            blocks = []
            for i in range(8):
                failures, n = map(sum, zip(*tally[i, arm, label], strict=True))
                total += n
                errors += failures
                blocks.append(failures / n)
            arms.append(estimate(blocks))
        rates[label] = [mean(a["blocks"][i] for a in arms) for i in range(8)]
        output[str(label)] = {
            "errors": errors,
            "total": total,
            "per_arm": arms,
            "rate": estimate(rates[label]),
        }
    output["error_asymmetry"] = estimate(
        [b - a for a, b in zip(rates[0], rates[1], strict=True)]
    )
    return output


def both():
    return {k: compute(k) for k in ("p20-kingston-v2", "p20r-fez")}


if __name__ == "__main__":
    print(json.dumps(both(), indent=2))
