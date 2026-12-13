import json
from itertools import product
from math import comb
from pathlib import Path

import pytest

from classical import atomic, atomic_recount

ROOT = Path(__file__).resolve().parents[1] / "classical" / "data"


def test_all_periodic_states_and_averaged_transition():
    def step(x, z):
        return (x + x + 1 - (x % 2) + 2 * z) % 256

    for x in range(256):
        transition = [step(x, z) for z in range(128)]
        assert set(transition) == set(range(1 - x % 2, 256, 2))
        assert x not in transition
        assert sum(step(f, z) == x for z, f in enumerate(transition)) == 1
        assert sum(step(step(f, z), z) == f for z, f in enumerate(transition)) == 2
    for x, z in product(range(256), range(128)):
        a, b = (170 - 2 * z) % 256, (85 - 2 * z) % 256
        assert step(a, z) == b and step(b, z) == a
        assert (step(step(x, z), z) == x) == (x in (a, b))
        assert (128 * (x - (a if x % 2 == 0 else b))) % 256 == 0


def test_binomial_summation():
    for n in range(1, 30):
        for k in range(n + 1):
            assert (
                atomic_recount.fair_tail(k, n)
                == sum(comb(n, j) for j in range(k, n + 1)) / 2**n
            )


def test_archived_updates():
    for d in sorted(ROOT.glob("p24*")):
        record = json.loads((d / "analysis.json").read_text())
        assert record == atomic.analyze(atomic.verify_files(d))
        assert not any(record["errors"].values())
        assert atomic_recount.check(d) == json.loads((d / "recount.json").read_text())


def test_corrupt_archive_is_detected(tmp_path):
    (tmp_path / "acquisition.json").write_bytes(
        (ROOT / "p24" / "acquisition.json").read_bytes()
    )
    (tmp_path / "records.csv.gz").write_bytes(b"bad")
    with pytest.raises(ValueError, match="changed gzip"):
        atomic.verify_files(tmp_path)


def test_replication_lock():
    from classical import replication

    target = json.loads((ROOT / "replication.json").read_text())
    assert replication.results() == target
    assert target["combined_new_only"]["n"] == 262144
    assert target["combined_new_only"]["count"] == 131229
