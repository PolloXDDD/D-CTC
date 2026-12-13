"""Finite exact calculations conditional on a frozen packet record. No sampling."""

from itertools import permutations
from math import comb

from dctc.beacon import require

from .sources import PULSES, N


def stratified(groups, width=256):
    """Exact conditional hypergeometric convolution using integer weights."""
    weights = [1]
    seen = expected = 0
    normalizer = 1
    for n, m, x in groups:
        require(
            0 <= m <= width
            and 0 <= n <= width
            and max(0, n + m - width) <= x <= min(m, n),
            "invalid stratum",
        )
        pm = [comb(m, i) * comb(width - m, n - i) for i in range(min(n, m) + 1)]
        new = [0] * (len(weights) + len(pm) - 1)
        for k, w in enumerate(weights):
            for i, v in enumerate(pm):
                new[k + i] += w * v
        weights = new
        normalizer *= comb(width, n)
        expected += n * m
        seen += x
    require(sum(weights) == normalizer, "convolution size")
    extreme = sum(
        w
        for j, w in enumerate(weights)
        if abs(width * j - expected) >= abs(width * seen - expected)
    )
    return {
        "observed": seen,
        "expected": expected / width,
        "upper_p": sum(weights[seen:]) / normalizer,
        "two_sided_p": extreme / normalizer,
    }


def pulse_permutation(rows):
    """Permute whole equal-size route blocks with arbitrary within-block dependence."""
    k = len(rows)
    flags = [int("".join(str(x) for x, _ in group), 2) for group in rows]
    hits = [int("".join(str(y) for _, y in group), 2) for group in rows]
    table = [[(r & h).bit_count() for h in hits] for r in flags]
    obs = sum(table[i][i] for i in range(k))
    expected = sum(map(sum, table))
    upper = two = total = 0
    for order in permutations(range(k)):
        v = sum(table[j][i] for i, j in enumerate(order))
        upper += v >= obs
        two += abs(k * v - expected) >= abs(k * obs - expected)
        total += 1
    return {
        "observed": obs,
        "expected": expected / k,
        "permutations": total,
        "upper_p": upper / total,
        "two_sided_p": two / total,
    }


def summarize(triples):
    require(len(triples) == N, "number of records")
    groups = []
    rows = []
    for g in range(PULSES):
        a = []
        for y, r, z in triples[g * 256 : (g + 1) * 256]:
            # This second decoder acts only after acquisition. It never writes a response.
            hit = int(y == ((z % 2) * 2 + z // 2))
            a.append((r, hit))
        rows.append(a)
        groups.append(
            (sum(r for r, _ in a), sum(h for _, h in a), sum(r * h for r, h in a))
        )
    n = sum(x[0] for x in groups)
    m = sum(x[1] for x in groups)
    x = sum(x[2] for x in groups)
    require(0 < n < N, "need both routes")
    maskp = sum(
        comb(N, i) * 3 ** (N - i)
        for i in range(N + 1)
        if abs(4 * i - N) >= abs(4 * m - N)
    ) / (4**N)
    return {
        "n": N,
        "groups": [list(g) for g in groups],
        "connected": n,
        "interrupted": N - n,
        "hits_connected": x,
        "hits_interrupted": m - x,
        "connected_rate": x / n,
        "interrupted_rate": (m - x) / (N - n),
        "difference": x / n - (m - x) / (N - n),
        "pooled_rate": m / N,
        "stratified": stratified(groups),
        "whole_pulse": pulse_permutation(rows),
        "quarter_two_sided_p": maskp,
    }
