"""Hardware circuit designs. Bit i occupies position -1-i in an IBM bitstring."""

from dataclasses import dataclass
from itertools import product
from random import Random

from qiskit import QuantumCircuit


@dataclass(frozen=True)
class Design:
    backend: str
    layout: tuple[int, ...]
    shots: int
    blocks: int
    seed: int
    bits: str
    conditions: tuple[tuple[int, ...], ...]
    labels: tuple[str, ...]
    build: object
    max_seconds: int = 45

    def schedule(self):
        random = Random(self.seed)
        for block in range(self.blocks):
            rows = list(self.conditions)
            random.shuffle(rows)
            for row in rows:
                yield {"block": block, **dict(zip(self.labels, row, strict=True))}


def late_swap(s, b, r):
    q = QuantumCircuit(3, 4, name="late_swap")
    if s:
        q.x(0)
    q.barrier()
    q.measure(0, 0)
    q.barrier()
    q.x(1 if b else 2)
    q.barrier()
    q.swap(0, 1 + r)
    q.barrier()
    q.measure([0, 1, 2], [1, 2, 3])
    return q


DESIGNS = {
    "p01": Design(
        "ibm_fez",
        (23, 22, 24),
        256,
        16,
        2026121301,
        "AFLR",
        tuple(product(range(2), repeat=3)),
        ("s", "b", "r"),
        late_swap,
    )
}


def branch_swap(s, k, phase):
    """p=k/4. Route a different qubit to C on each measured branch."""
    from math import asin, pi, sqrt

    q = QuantumCircuit(3, 4, name="branch_swap")
    if s:
        q.x(0)
    q.barrier()
    q.measure(0, 0)
    q.barrier()
    q.ry(phase * 2 * asin(sqrt(k / 4)), 1)
    q.ry(2 * pi / 3, 2)
    q.barrier()
    with q.if_test((q.clbits[0], 0)) as opposite:
        q.swap(0, 1)
    with opposite:
        q.swap(0, 2)
    q.barrier()
    q.measure([0, 1, 2], [1, 2, 3])
    return q


DESIGNS["p02"] = Design(
    "ibm_kingston",
    (49, 38, 50),
    128,
    12,
    2026121302,
    "AFLR",
    tuple(product(range(2), range(5), (-1, 1))),
    ("s", "k", "phase"),
    branch_swap,
)
