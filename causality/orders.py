"""Exact certificates for a convex decomposition of a measured two-station table."""

import argparse
import json
from fractions import Fraction as F
from itertools import product

from .photons import B2, FOLDER, bits, normalized, read, reduce_pair


def strategy(order, f, g):
    """Bit u of f is its value on u. Bit 2*x1+x2 of g is its value on (x1,x2)."""
    selected = []
    for i, (x1, x2) in enumerate(B2):
        first = (f >> (x1 if order == 12 else x2)) & 1
        other = (g >> i) & 1
        answer = (first, other) if order == 12 else (other, first)
        selected.extend([int(a == answer) for a in B2])
    return tuple(selected)


KEYS = list(product((12, 21), range(4), range(16)))
COLUMNS = [strategy(*key) for key in KEYS]
# Normalization plus the first three outcomes of each input. The fourth follows.
KEEP = [i for i in range(16) if i % 4 != 3]
REDUCED = [tuple([1] + [col[i] for i in KEEP]) for col in COLUMNS]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def solve_columns(matrix, y):
    """Unique exact solution for independent active columns. Check surplus rows."""
    a = [[F(t) for t in row] + [F(v)] for row, v in zip(matrix, y, strict=True)]
    n = len(a[0]) - 1
    for j in range(n):
        pivot = next(k for k in range(j, len(a)) if a[k][j])
        a[j], a[pivot] = a[pivot], a[j]
        a[j] = [v / a[j][j] for v in a[j]]
        for k, row in enumerate(a):
            if k != j and row[j]:
                a[k] = [v - row[j] * b for v, b in zip(row, a[j], strict=True)]
    if any(any(row) for row in a[n:]):
        raise ValueError("inconsistent certificate")
    return [row[-1] for row in a[:n]]


def constraints(target):
    full = [v for row in target for v in row]
    return [F(1)] + [full[i] for i in KEEP]


def find(target, sign):
    from scipy.optimize import linprog

    cost = [sign * int(k[0] == 12) for k in KEYS]
    y = constraints(target)
    eq = list(zip(*REDUCED, strict=True))
    ans = linprog(
        cost,
        A_eq=eq,
        b_eq=[float(v) for v in y],
        method="highs-ds",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    if not ans.success:
        raise ValueError(ans.message)
    active = [i for i, v in enumerate(ans.x) if v > 1e-12]
    exact = solve_columns([[r[i] for i in active] for r in eq], y)
    dual = [F(float(v)).limit_denominator(100000) for v in ans.eqlin.marginals]
    weights = [[*KEYS[i], str(w)] for i, w in zip(active, exact, strict=True) if w]
    endpoint = sum(w for i, w in zip(active, exact, strict=True) if KEYS[i][0] == 12)
    proof = {
        "order_12": str(endpoint),
        "decimal": float(endpoint),
        "weights": weights,
        "dual": list(map(str, dual)),
    }
    verify(target, proof, sign)
    return proof


def verify(target, proof, sign):
    """No optimization or numerical tolerance needed for certificate verification."""
    alpha = [F(0)] * len(KEYS)
    for i, j, k, w in proof["weights"]:
        pos = KEYS.index((i, j, k))
        if F(w) <= 0 or alpha[pos]:
            raise ValueError("nonpositive or duplicate weight")
        alpha[pos] = F(w)
    if sum(alpha) != 1:
        raise ValueError("total weight")
    reconstructed = [dot(row, alpha) for row in zip(*COLUMNS, strict=True)]
    if reconstructed != [v for row in target for v in row]:
        raise ValueError("mismatched observations")
    endpoint = sum(w for k, w in zip(KEYS, alpha, strict=True) if k[0] == 12)
    if endpoint != F(proof["order_12"]) or float(endpoint) != proof["decimal"]:
        raise ValueError("weight of first order")
    dual = list(map(F, proof["dual"]))
    if any(
        dot(col, dual) > sign * int(key[0] == 12)
        for col, key in zip(REDUCED, KEYS, strict=True)
    ):
        raise ValueError("dual constraint")
    if dot(constraints(target), dual) != sign * endpoint:
        raise ValueError("dual gap")
    return endpoint


def targets():
    q, _ = normalized(read()[0])
    return {
        "uniform_external_settings": reduce_pair(q),
        **{bits(e): reduce_pair(q, e) for e in B2},
    }


def build():
    return {
        name: {"minimum": find(table, 1), "maximum": find(table, -1)}
        for name, table in targets().items()
    }


def replay(proofs):
    data = targets()
    if proofs.keys() != data.keys():
        raise ValueError("setting labels")
    results = {}
    for label, q in data.items():
        lo = verify(q, proofs[label]["minimum"], 1)
        hi = verify(q, proofs[label]["maximum"], -1)
        results[label] = {"minimum": float(lo), "maximum": float(hi)}
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solve", action="store_true")
    if p.parse_args().solve:
        print(json.dumps(build(), indent=2))
    else:
        print(
            json.dumps(
                replay(json.loads((FOLDER / "certificates.json").read_text())), indent=2
            )
        )
