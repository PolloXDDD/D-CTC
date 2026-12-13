"""Independent, direct check of P22 data with SciPy and exact block permutations.

Signature and public-commit verification belong to series2.packets. This routine
decodes raw public bytes again without relying on its masking or score code.
"""

import json
from itertools import permutations
from math import factorial
from pathlib import Path

import numpy as np
from scipy.stats import binom, hypergeom

BASE = Path(__file__).resolve().parent / "data" / "p22-first"


def read(name):
    return json.loads((BASE / f"{name}.json").read_text())


def recount():
    p = read("pulses")
    nist = bytes.fromhex("".join(v["outputValue"][:64] for v in p["nist"]))
    drand = bytes.fromhex("".join(v["randomness"] for v in p["drand"]))
    routes = np.unpackbits(np.frombuffer(nist, dtype=np.uint8)).reshape(8, 256)
    masks = np.unpackbits(np.frombuffer(drand, dtype=np.uint8)).reshape(2048, 2)
    log = np.array(read("early")["rows"], dtype=np.int64)
    word = 2 * (log[:, 2] > log[:, 1]) + (log[:, 4] > log[:, 3])
    if not np.array_equal(word, log[:, 0]):
        raise ValueError("wrong early labels")
    mask = masks @ np.array([2, 1])
    parity = (word // 2 + word % 2) % 2
    response = mask ^ (parity * 3)
    for i, line in enumerate(read("late")["rows"]):
        if (
            line[:6]
            != [word[i], routes.flat[i], mask[i], response[i], f"{response[i]:02x}", ""]
            or line[6] <= 0
        ):
            raise ValueError("response or closed leg mismatch")
    hits = (response == word).astype(int).reshape(8, 256)
    connected = routes.sum(axis=1).astype(int)
    marked = hits.sum(axis=1)
    observed = (routes * hits).sum(axis=1)
    psize = int(connected.sum())
    xp = int(observed.sum())
    total = int(marked.sum())
    dist = np.array([1.0])
    for n, m in zip(connected, marked, strict=True):
        weights = hypergeom.pmf(np.arange(m + 1), 256, m, n)
        dist = np.convolve(dist, weights)
    mean = float(connected @ marked / 256)
    if abs(dist.sum() - 1) > 1e-10:
        raise ValueError("probabilities do not sum to unity")
    ix = np.abs(np.arange(len(dist)) - mean) >= abs(xp - mean)
    matrix = hits @ routes.T
    scores = np.array([matrix[range(8), a].sum() for a in permutations(range(8))])
    if len(scores) != factorial(8):
        raise ValueError("missing whole-block permutation")
    raw = np.arange(2049)
    pool = binom.pmf(raw, 2048, 0.25)[np.abs(raw - 512) >= abs(total - 512)]
    return {
        "counts": np.stack([connected, marked, observed], 1).tolist(),
        "source_histogram": np.bincount(word, minlength=4).tolist(),
        "hit_by_source": [
            [int(np.sum((word == i) & (response == word))), int(np.sum(word == i))]
            for i in range(4)
        ],
        "connected": psize,
        "all_hits": total,
        "connected_hits": xp,
        "upper": float(dist[xp:].sum()),
        "two_sided": float(dist[ix].sum()),
        "whole_upper": float(np.mean(scores >= xp)),
        "whole_two": float(
            np.mean(abs(scores - scores.mean()) >= abs(xp - scores.mean()))
        ),
        "pooled_two": float(pool.sum()),
    }


if __name__ == "__main__":
    print(json.dumps(recount(), indent=2))
