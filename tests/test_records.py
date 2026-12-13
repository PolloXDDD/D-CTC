"""Checks use the actual shot files, circuit syntax and deterministic identities."""

import json
from itertools import product
from pathlib import Path

import pytest

from dctc.analyze import analyze
from dctc.designs import get_design
from dctc.evidence import read_run
from dctc.temporal import sign_tail

RESULTS = Path(__file__).resolve().parents[1] / "results"


@pytest.mark.parametrize(
    "folder",
    [f.parent for f in sorted(RESULTS.glob("*/analysis.json"))],
    ids=lambda f: f.name,
)
def test_replay(folder):
    def compare(computed, stored):
        if isinstance(stored, dict):
            assert set(computed) == set(stored)
            for k, v in stored.items():
                compare(computed[k], v)
        elif isinstance(stored, (float, list)):
            assert computed == pytest.approx(stored, abs=1e-11)
        else:
            assert computed == stored

    compare(
        json.loads(analyze(folder)), json.loads((folder / "analysis.json").read_text())
    )


@pytest.mark.parametrize(
    "folder",
    [f.parent for f in sorted(RESULTS.glob("*/manifest.json"))],
    ids=lambda f: f.name,
)
def test_hardware_manifest(folder):
    meta = json.loads((folder / "manifest.json").read_text())
    design = get_design(meta["protocol"])
    assert list(design.layout) == meta["layout"]
    assert meta["provider"] == "IBM Quantum"
    assert meta["circuit_key"] == list(design.labels)
    programs = json.loads((folder / "circuits.json").read_text())
    assert set(programs) == {",".join(map(str, row)) for row in design.conditions}
    assert all(program.startswith("OPENQASM 3.0;") for program in programs.values())
    assert all(
        program.count(" = measure ") == len(design.bits)
        for program in programs.values()
    )
    pubs = read_run(folder)
    assert len(pubs) == len(design.conditions) * design.blocks
    assert len(pubs[0][1][design.bits[0]]) == meta["shots_per_pub"]


def test_independent_bit_order_crosscheck():
    folder = RESULTS / "p01-fez"
    rows = json.loads((folder / "manifest.json").read_text())["schedule"]
    same_seed = same_final = same_late = 0
    for row, line in zip(
        rows, (folder / "shots.jsonl").read_text().splitlines(), strict=True
    ):
        w = row["b"] ^ row["r"]
        for bitstring in json.loads(line)["bitstrings"]:
            number = int(bitstring, 2)
            same_seed += (number & 1) == row["s"]
            same_final += ((number >> 1) & 1) == w
            same_late += (number & 1) == w
    assert (same_seed, same_final, same_late) == (32581, 32096, 16383)


@pytest.mark.parametrize("weights", [[0], [-2, 0, 1], [2, 2, -4, 6, 0, 4]])
def test_integer_sign_tail(weights):
    sums = [
        sum(s * w for s, w in zip(signs, weights, strict=True))
        for signs in product((-1, 1), repeat=len(weights))
    ]
    for observed in set(sums):
        assert sign_tail(weights, observed) == sum(
            abs(total) >= abs(observed) for total in sums
        )
