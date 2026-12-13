"""Recount P28 from the two file reads and pulse bytes, independently of the pair formula."""

import json
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

ROOT = Path(__file__).resolve().parent / "data" / "p28-first"


def bit(stream, i):
    return (stream[i // 8] >> (7 - i % 8)) & 1


def recover(folder=ROOT):
    early = json.loads((folder / "early.json").read_text())["early"]
    reply = json.loads((folder / "late.json").read_text())
    challenge = json.loads((folder / "pulses.json").read_text())
    data = []
    for minute, record in enumerate(challenge["nist"]):
        source = bytes.fromhex(record["outputValue"])
        later = b"".join(
            bytes.fromhex(p["randomness"])
            for p in challenge["drand"][minute * 2 : minute * 2 + 2]
        )
        if len(later) != 64 or len(source) != 64:
            raise ValueError("bitstream alignment")
        for k in range(256):
            i = 256 * minute + k
            x = early[i]
            z = 2 * bit(later, 2 * k) + bit(later, 2 * k + 1)
            shared = bit(source, k)
            direct = 1 - bit(source, 256 + k)
            actual = reply["pread"][1 - shared][i]
            unchanged = reply["pread"][shared][i]
            if unchanged != x or actual != 2 * x + 1 - x % 2 + 2 * z:
                raise ValueError("file data")
            row = reply["rows"][i]
            if (
                row[:5] != [x, shared, 1 - direct, z, x]
                or row[5 + 2 * (1 - shared) + (1 - direct)] != actual
            ):
                raise ValueError("path or label")
            # Test period two from the actual file read. No pair lookup.
            hit = int((2 * actual + 1 - actual % 2 + 2 * z) % 8 == x)
            data.append([shared, direct, hit, int(x // 4 == 0)])
    if len(data) != 2048:
        raise ValueError("length")
    return np.asarray(data, dtype=np.int64).T.reshape(4, 8, 256)


def tails(group, hit, include):
    dist = np.ones(1, dtype=float)
    expected = Fraction(0)
    for split, event, active in zip(group, hit, include, strict=True):
        population = int(active.sum())
        size = int(split @ active)
        marks = int(event @ active)
        if not population:
            continue
        expected += Fraction(size * marks, population)
        dist = np.convolve(
            dist,
            hypergeom.pmf(np.arange(min(size, marks) + 1), population, marks, size),
        )
    if abs(float(dist.sum()) - 1) > 1e-11:
        raise ValueError("lost probability")
    scores = group @ (hit * include).T
    observed = int(scores.trace())
    distance = abs(observed - expected)
    orders = np.array(list(permutations(range(8))))
    all_scores = scores[np.arange(8), orders].sum(axis=1)
    delta = abs(observed * 8 - int(scores.sum()))
    return {
        "observed": observed,
        "expected": float(expected),
        "upper": float(sum(dist[observed:])),
        "two_sided": float(
            sum(p for j, p in enumerate(dist) if abs(j - expected) >= distance)
        ),
        "permutation_upper": float(np.mean(all_scores >= observed)),
        "permutation_two_sided": float(
            np.mean(np.abs(all_scores * 8 - scores.sum()) >= delta)
        ),
    }


def recount(folder=ROOT):
    shared, direct, hit, low = recover(folder)
    every = np.ones_like(shared)
    primary = json.loads((folder / "analysis.json").read_text())
    report = {
        "shared_support": tails(shared, hit, every),
        "direct_support_on_shared": tails(direct, hit, shared),
        "shared_low_half": tails(shared, low, every),
    }
    for name, values in report.items():
        result = primary["tests"][name]
        for k, v in values.items():
            if k.startswith("permutation_"):
                expected = result["whole_blocks"][k.removeprefix("permutation_") + "_p"]
            else:
                expected = result["conditional"][k]
            if abs(expected - v) > 1e-11:
                raise ValueError("probability mismatch")
    return report


if __name__ == "__main__":
    print(json.dumps(recount(), indent=2))
