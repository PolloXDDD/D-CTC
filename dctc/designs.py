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


def branch_swap(s, k, phase, arm=2):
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
    if arm == 2:
        with q.if_test((q.clbits[0], 0)) as opposite:
            q.swap(0, 1)
        with opposite:
            q.swap(0, 2)
    elif arm in (1, 3):
        if arm == 3:
            q.delay(4096, [0, 1, 2], unit="dt")
            q.barrier()
        q.swap(0, 1 + s)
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


def coherent_pair(j, sign, seed, arm):
    """R is the single input and report port. C has no measurement or feedforward."""
    from math import pi

    q = QuantumCircuit(2, 1, name="coherent_pair")
    q.ry(sign * (2 * j - 1) * pi / 4, 0)
    if seed:
        q.x(1)
    q.h(1)
    q.barrier()
    if arm in (0, 1):
        q.swap(0, 1)
        q.barrier()
        q.ry(sign * pi / 4, 1)
        q.cry(pi - sign * pi / 2, 0, 1)
        q.barrier()
        if arm == 1:
            q.h(0)
    else:
        q.ry(sign * pi / 2, 0)
    q.measure(0, 0)
    return q


DESIGNS["p03"] = Design(
    "ibm_marrakesh",
    (5, 6),
    128,
    12,
    2026121303,
    "Y",
    tuple(product(range(2), (-1, 1), range(2), range(3))),
    ("j", "sign", "seed", "arm"),
    coherent_pair,
)


DESIGNS["p04"] = Design(
    "ibm_kingston",
    (49, 38, 50),
    96,
    12,
    2026121304,
    "AFLR",
    tuple(product(range(2), (0, 4), (-1, 1), range(4))),
    ("s", "k", "phase", "arm"),
    branch_swap,
)


def parity_port(k, sign, seed, arm):
    """Purify a diagonal input on E and R. Return port C stays unmeasured."""
    from math import asin, sqrt

    q = QuantumCircuit(3, 2, name="parity_port")
    # R=0, E=1, C=2 in the program.
    q.ry(sign * 2 * asin(sqrt(k / 4)), 1)
    q.cx(1, 0)
    if seed:
        q.x(2)
    if arm == 0:
        q.h(2)
        q.s(2)
    q.barrier()
    if arm in (0, 1):
        q.cx(2, 0)
        q.cx(0, 2)
    elif arm == 3:
        q.h([0, 1])
    q.barrier()
    q.measure([0, 1], [0, 1])
    return q


PARITY_ROWS = tuple(product(range(5), (-1, 1), range(2), range(2))) + tuple(
    (2, h, 0, a) for h, a in product((-1, 1), (2, 3))
)
DESIGNS["p05"] = Design(
    "ibm_fez",
    (23, 22, 24),
    96,
    12,
    2026121305,
    "YE",
    PARITY_ROWS,
    ("k", "sign", "seed", "arm"),
    parity_port,
)

DESIGNS["p05r"] = Design(
    "ibm_kingston",
    (105, 117, 106),
    96,
    12,
    2026121355,
    "YE",
    PARITY_ROWS,
    ("k", "sign", "seed", "arm"),
    parity_port,
)


TEMPORAL_PAIRS = (
    (22, 23),
    (58, 71),
    (142, 143),
    (147, 137),
    (114, 115),
    (122, 123),
    (98, 111),
    (94, 95),
)
TEMPORAL_LAYOUT = tuple(p[i] for i in (0, 1) for p in TEMPORAL_PAIRS)
TEMPORAL_BITS = "ABCDEFGH"


def addressed(slot, word=None):
    early = word is None
    q = QuantumCircuit(8 if early else 16, 8 if early else 16, name="addressed")
    for i in range(8):
        q.x(i)
        q.delay(16 * (slot + 1), i, unit="dt")
        q.x(i)
    q.barrier()
    if early:
        q.h(range(8))
    else:
        for i in range(8):
            if word & (1 << (7 - i)):
                q.x(i + 8)
        q.barrier()
        for i in range(8):
            q.swap(i, i + 8)
    q.barrier()
    q.measure(range(q.num_qubits), range(q.num_clbits))
    return q


DESIGNS["p06a"] = Design(
    "ibm_fez",
    TEMPORAL_LAYOUT[:8],
    64,
    1,
    2026121306,
    TEMPORAL_BITS,
    tuple((t,) for t in range(32)),
    ("slot",),
    addressed,
    30,
)


def get_design(name):
    if name != "p06b":
        return DESIGNS[name]
    from .beacon import read_challenge

    return Design(
        "ibm_fez",
        TEMPORAL_LAYOUT,
        64,
        1,
        2026121366,
        TEMPORAL_BITS + TEMPORAL_BITS.lower(),
        tuple(enumerate(read_challenge())),
        ("slot", "word"),
        addressed,
        30,
    )


def teleport_port(s, b, basis, loss, arm):
    """C, M, I and an initially empty drain. U and V are Bell readout bits."""
    from math import pi

    c, m, i, d = range(4)
    q = QuantumCircuit(4, 5, name="teleport_port")
    if s:
        q.x(c)
    q.barrier()
    q.measure(c, 0)
    q.barrier()
    q.h(m)
    q.cx(m, c)
    q.barrier()
    if b:
        q.x(i)
    if basis in (1, 2):
        q.h(i)
    if basis == 2:
        q.s(i)
    q.barrier()
    q.cx(i, m)
    q.h(i)
    q.barrier()
    q.measure([i, m], [1, 2])
    q.barrier()
    if arm != 2:
        with q.if_test((q.clbits[2], 1)):
            q.x(c)
        with q.if_test((q.clbits[1], 1)):
            q.z(c)
    q.barrier()
    if arm == 0:
        q.cry(pi / 2 if loss == 1 else 2 * pi / 3, c, d)
        q.cx(d, c)
    else:
        if basis == 2:
            q.sdg(c)
        if basis in (1, 2):
            q.h(c)
    q.barrier()
    q.measure([c, d], [3, 4])
    return q


TELEPORT_ROWS = tuple(
    (s, b, basis, loss, 0)
    for s, b, basis, loss in product(range(2), range(2), range(2), (1, 2))
) + tuple(
    (0, b, basis, 0, arm) for b, basis, arm in product(range(2), range(3), (1, 2))
)
DESIGNS["p07"] = Design(
    "ibm_kingston",
    (50, 49, 38, 51),
    128,
    12,
    2026121307,
    "AUVFD",
    TELEPORT_ROWS,
    ("s", "b", "basis", "loss", "arm"),
    teleport_port,
)


def late_coin(s, k, mask, cut):
    """A is measured before either random bit is prepared. F and L follow SWAP."""
    from math import asin, pi, sqrt

    c, l, b, u = range(4)
    q = QuantumCircuit(4, 5, name="late_coin")
    if s:
        q.x(c)
    q.h(c)
    q.s(c)
    q.barrier()
    q.measure(c, 0)
    q.barrier()
    q.ry(2 * asin(sqrt(k / 4)), b)
    q.ry(pi / 2, u)
    q.barrier()
    q.measure([b, u], [1, 2])
    q.barrier()
    with q.if_test((q.clbits[1 + cut], 1 - mask)):
        q.x(l)
    q.barrier()
    q.swap(c, l)
    q.barrier()
    q.measure([c, l], [3, 4])
    return q


DESIGNS["p08"] = Design(
    "ibm_marrakesh",
    (5, 6, 34, 148),
    160,
    12,
    2026121308,
    "ABUFL",
    tuple(product(range(2), (1, 2, 3), range(2), range(2))),
    ("s", "k", "mask", "cut"),
    late_coin,
)


def weak_exchange(k, b, s, arm):
    """Tag the input in a coherent memory, then vary the exchange angle."""
    from math import pi

    c, m, l = range(3)
    q = QuantumCircuit(3, 2, name="weak_exchange")
    if s:
        q.x(c)
    q.h(c)
    q.barrier()
    q.cx(c, m)
    q.barrier()
    if b:
        q.x(l)
    q.barrier()
    theta = pi * k / 16
    q.rxx(theta, c, l)
    q.ryy(theta, c, l)
    q.barrier()
    if arm == 2:
        q.ryy(-theta, c, l)
        q.rxx(-theta, c, l)
        q.barrier()
    if arm == 0:
        q.measure([m, l], [0, 1])
    else:
        q.h([m, c])
        q.measure([m, c], [0, 1])
    return q


EXCHANGE_ROWS = tuple(product((0, 1, 2, 4, 8), range(2), range(2), range(2))) + tuple(
    product((4, 8), range(2), range(2), (2,))
)
DESIGNS["p09"] = Design(
    "ibm_fez",
    (23, 24, 22),
    80,
    12,
    2026121309,
    "MV",
    EXCHANGE_ROWS,
    ("k", "b", "s", "arm"),
    weak_exchange,
)


def driven_port(s, h, axis, k, order):
    """Damped, driven wire and a tunable coherent probe."""
    from math import pi

    c, m, d = range(3)
    q = QuantumCircuit(3, 2, name="driven_port")
    if s:
        q.x(c)
    q.h(c)
    q.s(c)
    q.barrier()

    def probe():
        if axis == 0:
            q.h(c)
        q.ry(k * pi / 12, m)
        q.cry(-k * pi / 6, c, m)
        if axis == 0:
            q.h(c)
        q.barrier()

    if order in (0, 2):
        probe()
    q.cry(2 * pi / 3, c, d)
    q.cx(d, c)
    q.barrier()
    q.ry(h * pi / 2, c)
    q.barrier()
    if order == 1:
        probe()
    q.h(m)
    if order == 2:
        q.h(c)
        q.measure([m, c], [0, 1])
    else:
        q.measure([m, d], [0, 1])
    return q


DESIGNS["p10"] = Design(
    "ibm_marrakesh",
    (148, 147, 149),
    80,
    12,
    2026121310,
    "MV",
    tuple(product(range(2), (-1, 1), range(2), (1, 3, 6), range(2)))
    + tuple(product(range(2), (-1, 1), (0,), (1, 3, 6), (2,))),
    ("s", "h", "axis", "k", "order"),
    driven_port,
)


# Independent targeted runs for the largest positive individual P09 alignment.
FOLLOWUP_ROWS = tuple(product((0, 1), range(2), range(2), (0,)))
for protocol_name, backend_name, qubits, shuffle in (
    ("p11", "ibm_fez", (23, 24, 22), 2026121311),
    ("p11r", "ibm_kingston", (105, 106, 117), 2026121351),
):
    DESIGNS[protocol_name] = Design(
        backend_name,
        qubits,
        256,
        20,
        shuffle,
        "MV",
        FOLLOWUP_ROWS,
        ("k", "b", "s", "arm"),
        weak_exchange,
    )


def dual_emission(s, h, a, arm):
    """Two symmetric excitations. Only emitted wires are read in arm 0."""
    from math import pi

    c, e, f = range(3)
    q = QuantumCircuit(3, 2, name="dual_emission")
    if s % 2:
        q.x(c)
    if s >= 2:
        q.h(c)
    if s >= 4:
        q.s(c)
    q.barrier()

    def split(p):
        q.cry(pi / 2, c, p)
        q.cx(p, c)
        q.barrier()

    if arm != 3:
        split(e)
    if arm < 2:
        q.ry(h * pi / 2, c)
        q.rz(pi / 2, c)
        q.barrier()
    if arm != 2:
        split(f)
    ports = ([e, f], [c, f], [c, e], [c, f])[arm]
    if a == 1:
        q.sdg(ports)
    if a != 2:
        q.h(ports)
    q.measure(ports, [0, 1])
    return q


DUAL_ROWS = tuple(product(range(2), (-1, 1), range(3), (0, 1))) + tuple(
    product(range(6), (0,), range(3), (2, 3))
)
for protocol_name, backend_name, qubits, shuffle in (
    ("p13", "ibm_kingston", (105, 106, 117), 2026121313),
    ("p13r", "ibm_fez", (23, 24, 22), 2026121353),
):
    DESIGNS[protocol_name] = Design(
        backend_name,
        qubits,
        80,
        12,
        shuffle,
        "UV",
        DUAL_ROWS,
        ("s", "h", "a", "arm"),
        dual_emission,
    )


def three_cycle(arm, seed, choice, *, coding=0, delay=0, invert=0):
    """Move local carrier bits to memory, then apply a three-party interaction once."""
    q = QuantumCircuit(6, 9, name="three_cycle")
    for i, c in enumerate((0, 2, 4)):
        if (seed >> i) & 1:
            q.x(c)
        if arm != 2:
            q.h(c)
            q.s(c)
    q.barrier()
    for c in (0, 2, 4):
        q.cx(c, c + 1)
        q.cx(c + 1, c)
    q.barrier()
    if coding:
        q.x([1, 3, 5])
    if delay:
        q.delay(8192, list(range(6)), unit="dt")
    if coding or delay:
        q.barrier()
    for i, c in enumerate((0, 2, 4)):
        if arm == 1:
            q.h(c)
        elif (choice >> i) & 1:
            q.x(c)
    q.measure([0, 2, 4], [3, 4, 5])
    q.barrier()
    for i, c in enumerate((0, 2, 4)):
        with q.if_test((q.clbits[3 + i], 1)):
            q.x(c)
            q.x(c + 1)
    q.barrier()
    if coding:
        q.x([1, 3, 5])
    q.measure([1, 3, 5], [0, 1, 2])
    q.barrier()

    def conjunction(inverted, plain):
        q.x(inverted)
        q.rccx(inverted, plain, 0)
        q.x(inverted)

    q.swap(0, 2)
    q.swap(4, 5)
    conjunction(4, 1)
    q.swap(0, 2)
    q.swap(2, 3)
    conjunction(2, 4)
    q.swap(4, 5)
    q.swap(0, 4)
    conjunction(1, 2)
    q.swap(2, 3)
    q.swap(0, 4)
    q.barrier()
    if invert:
        q.x([0, 2, 4])
    q.measure([0, 2, 4], [6, 7, 8])
    return q


DESIGNS["p17"] = Design(
    "ibm_kingston",
    (3, 4, 2, 1, 16, 23),
    128,
    12,
    2026121317,
    "ABCXYZDEF",
    tuple(product((0,), (0, 7), range(8))) + tuple(product((1, 2), range(8), (0,))),
    ("arm", "seed", "choice"),
    three_cycle,
)


def cycle_diagnosis(seed, coding, delay, invert):
    return three_cycle(1, seed, 0, coding=coding, delay=delay, invert=invert)


for protocol_name, backend_name, qubits, shuffle in (
    ("p18", "ibm_kingston", (3, 4, 2, 1, 16, 23), 2026121318),
    ("p18r", "ibm_marrakesh", (109, 110, 108, 107, 118, 129), 2026121358),
):
    DESIGNS[protocol_name] = Design(
        backend_name,
        qubits,
        64,
        12,
        shuffle,
        "ABCXYZDEF",
        tuple(product(range(8), range(2), range(2), range(2))),
        ("seed", "coding", "delay", "invert"),
        cycle_diagnosis,
    )


def ensemble_probe(kind, tag, seed, axis, arm):
    """E,R enter as a product word or a coherent superposition. C is never read."""
    from math import acos, pi, sqrt

    q = QuantumCircuit(3, 2, name="ensemble_probe")
    if tag:
        q.x(0)
    if kind:
        q.h(0)
    q.cx(0, 1)
    if axis < 2:
        q.h(1)
        if axis == 1:
            q.s(1)
    q.ry(acos((-1) ** seed / sqrt(3)), 2)
    q.rz(pi / 4 + seed * pi, 2)
    q.barrier()
    if arm == 1:
        q.rxx(pi / 4, 1, 2)
        q.ryy(pi / 4, 1, 2)
        q.rzz(pi / 4, 1, 2)
    elif arm in (2, 3):
        q.swap(1, 2)
        if arm == 3:
            q.swap(1, 2)
    q.barrier()
    if axis < 2:
        if axis == 1:
            q.sdg(1)
        q.h(1)
    if arm == 4:
        q.h([0, 1])
    q.measure([0, 1], [0, 1])
    return q


for ident, processor, sites, shuffle in (
    ("p20", "ibm_kingston", (147, 148, 149), 2026121320),
    ("p20r", "ibm_fez", (143, 144, 145), 2026121360),
):
    DESIGNS[ident] = Design(
        processor,
        sites,
        48,
        8,
        shuffle,
        "ER",
        tuple(product(range(2), range(2), range(2), range(3), range(5))),
        ("kind", "tag", "seed", "axis", "arm"),
        ensemble_probe,
        max_seconds=32,
    )


def reference_cross(stored, target, copy, seed, route, delay):
    """Vary the physical bit during storage independently of its readout target."""
    from math import acos, pi, sqrt

    q = QuantumCircuit(3, 2, name="reference_cross")
    if stored:
        q.x(0)
    if copy:
        q.cx(0, 1)
    elif stored:
        q.x(1)
    q.ry(acos((-1) ** seed / sqrt(3)), 2)
    q.rz(pi / 4 + seed * pi, 2)
    q.barrier()
    if delay:
        q.delay(8192, [0, 1, 2], unit="dt")
    q.barrier()
    if route == 1:
        q.swap(1, 2)
    elif route == 2:
        q.swap(0, 1)
    q.barrier()
    if stored != target:
        q.x(0)
    q.measure([0, 1], [0, 1])
    return q


DESIGNS["p21"] = Design(
    "ibm_kingston",
    (147, 148, 149),
    48,
    8,
    2026121321,
    "ER",
    tuple(product(range(2), range(2), range(2), range(2), range(3), range(2))),
    ("stored", "target", "copy", "seed", "route", "delay"),
    reference_cross,
    max_seconds=24,
)


def phase_exchange(k, h, seed, arm):
    """Exchange with either phase, then measure only R. Arm 2 undoes the gate."""
    from math import pi

    q = QuantumCircuit(2, 1, name="phase_exchange")
    q.ry(k * pi / 4, 0)
    q.h(1)
    if seed == 1:
        q.s(1)
    else:
        q.sdg(1)
    q.barrier()
    q.rxx(-h * pi / 2, 0, 1)
    q.ryy(-h * pi / 2, 0, 1)
    q.barrier()
    if arm == 2:
        q.ryy(h * pi / 2, 0, 1)
        q.rxx(h * pi / 2, 0, 1)
        q.barrier()
    if arm != 1:
        q.h(0)
    q.measure(0, 0)
    return q


DESIGNS["p23"] = Design(
    "ibm_fez",
    (144, 143),
    48,
    8,
    2026121323,
    "R",
    tuple(product(range(8), (-1, 1), (-1, 1), range(3))),
    ("k", "h", "seed", "arm"),
    phase_exchange,
    max_seconds=22,
)


def four_labels(basis, sign, seed, arm, *, turn=None):
    """One encounter with a four-state counter. No computed candidate state enters."""
    from math import pi

    q = QuantumCircuit(4, 4, name="four_labels")
    a, p, m, r = range(4)
    if sign:
        q.x(r)
    if basis:
        q.ry(pi / 2, r)
    for i, site in enumerate([p, m]):
        if seed >> i & 1:
            q.x(site)
        q.h(site)
    q.barrier()
    if arm:
        # Deliberately basis-limited single-copy reference.
        if seed == 1:
            q.x(a)
            q.ry(-pi / 2, r)
    else:
        q.cx(p, a)
        q.swap(m, r)
        q.cry(-pi / 2, p, m)
        if turn is not None:
            q.barrier()
            q.rx(turn, m)
            q.barrier()
        # Negative-control relative-phase Toffoli. r holds the old low bit,
        # m holds the test outcome. Flip p only when the counter wraps.
        q.x(m)
        q.h(p)
        q.t(p)
        q.cx(m, p)
        q.tdg(p)
        # Remote CX(r,p) on a chain. The intermediate m is restored.
        q.cx(r, m)
        q.cx(m, p)
        q.cx(r, m)
        q.cx(m, p)
        q.t(p)
        q.cx(m, p)
        q.tdg(p)
        q.h(p)
        q.x(m)
    q.barrier()
    q.measure([a, r, p, m], [0, 1, 2, 3])
    return q


DESIGNS["p26"] = Design(
    "ibm_kingston",
    (57, 67, 68, 69),
    32,
    16,
    2026121326,
    "PMUV",
    tuple(product(range(2), range(2), range(4), [0]))
    + tuple(product(range(2), range(2), range(2), [1])),
    ("basis", "sign", "seed", "arm"),
    four_labels,
    max_seconds=10,
)


def rotated_labels(basis, sign, seed, setting):
    """P27 preserves the exact P26 circuit for the four baseline repeats."""
    from math import pi

    turn = (None, None, None, None, pi / 3, pi / 2, 2 * pi / 3, pi)[setting]
    return four_labels(basis, sign, seed, 0, turn=turn)


DESIGNS["p27"] = Design(
    "ibm_kingston",
    (57, 67, 68, 69),
    16,
    12,
    2026121327,
    "PMUV",
    tuple(product(range(2), range(2), range(2), range(8))),
    ("basis", "sign", "seed", "setting"),
    rotated_labels,
    max_seconds=8,
)
