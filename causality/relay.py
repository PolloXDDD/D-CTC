"""Post-hoc exact bounds on the perfect-bidirectional component in a pair marginal."""

import argparse
import json
from fractions import Fraction as F

from .orders import B2, FOLDER, find, targets, verify


def subtract(q):
    # T is one on the joint winning output for each input and zero elsewhere.
    possible = [row[2 * j + i] for (i, j), row in zip(B2, q, strict=True)]
    limit = min(possible)
    if not 0 <= limit < 1:
        raise ValueError("trivial or invalid relay")
    residual = [
        [(v - limit * int(k == 2 * j + i)) / (1 - limit) for k, v in enumerate(row)]
        for (i, j), row in zip(B2, q, strict=True)
    ]
    return limit, residual


def solve():
    proofs = {}
    for k, q in targets().items():
        peak, residual = subtract(q)
        proofs[k] = {"ceiling": str(peak), "forward_residual": find(residual, 1)}
    return proofs


def verify_all(known, proofs):
    tables = targets()
    if tables.keys() != proofs.keys():
        raise ValueError("incomplete")
    result = {}
    for k, q in tables.items():
        peak, residual = subtract(q)
        if peak != F(proofs[k]["ceiling"]):
            raise ValueError("wrong ceiling")
        verify(q, known[k]["minimum"], 1)
        verify(residual, proofs[k]["forward_residual"], 1)
        result[k] = [0, float(peak)]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solve", action="store_true")
    if parser.parse_args().solve:
        output = solve()
    else:
        output = verify_all(
            json.loads((FOLDER / "certificates.json").read_text()),
            json.loads((FOLDER / "relay.json").read_text()),
        )
    print(json.dumps(output, indent=2))
