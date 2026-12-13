from datetime import datetime
from pathlib import Path

from dctc.beacon import GAP, PERIOD, release, round_after
from dctc.temporal import sign_tail


def test_designated_round_is_first_eligible():
    pushed = "2026-12-13T03:20:45Z"
    n = round_after(pushed)
    assert n == 6723371
    assert (
        GAP
        <= (release(n) - datetime.fromisoformat(pushed)).total_seconds()
        < GAP + PERIOD
    )
    assert (release(n - 1) - datetime.fromisoformat(pushed)).total_seconds() < GAP


def test_all_early_shots_are_committed():
    import hashlib

    path = Path(__file__).resolve().parents[1] / "results/p06-early/shots.jsonl"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "3bf0ca3b014f2c0270abd5de6795e22a5fae8f7a4233ae50a5727434e33da7a8"
    )


def test_sign_tail_preserves_all_challenges():
    assert sign_tail([0] * 256, 0) == 2**256


def test_pulse_valid_and_tamper_rejected():
    import json
    from copy import deepcopy

    import pytest

    from dctc.beacon import OUT, verify

    record = json.loads(OUT.read_text())
    assert len(verify(record)) == 32
    for field in ("previous_signature", "signature", "randomness"):
        altered = deepcopy(record)
        value = altered["beacon"][field]
        altered["beacon"][field] = ("0" if value[0] != "0" else "1") + value[1:]
        with pytest.raises(ValueError):
            verify(altered)


def test_temporal_replay_and_independent_tail():
    import json

    from dctc.beacon import ROOT
    from dctc.temporal import temporal_analysis

    result = temporal_analysis()
    assert result == json.loads((ROOT / "results/p06-temporal.json").read_text())
    # A different representation checks bit endianness and all coefficients.
    pulse = json.loads((ROOT / "results/p06-challenge.json").read_text())["beacon"]
    bits = "".join(format(u, "08b") for u in bytes.fromhex(pulse["randomness"]))
    folder = ROOT / "results/p06-early"
    schedule = json.loads((folder / "manifest.json").read_text())["schedule"]
    weights = []
    wrong = 0
    for row, line in zip(
        schedule, (folder / "shots.jsonl").read_text().splitlines(), strict=True
    ):
        offset = 8 * row["slot"]
        word = int(bits[offset : offset + 8], 2)
        records = [int(v[::-1], 2) for v in json.loads(line)["bitstrings"]]
        wrong += sum((v ^ word).bit_count() for v in records)
        weights.extend(
            abs(2 * sum((v >> i) & 1 for v in records) - len(records)) for i in range(8)
        )
    assert result["early_matches"] == 16384 - wrong
    # Kronecker substitution with 257 bits per coefficient prevents carries.
    polynomial = 1
    for w in weights:
        polynomial += polynomial << (257 * w)
    degree = sum(weights)
    threshold = abs(16384 - 2 * wrong)
    mask = (1 << 257) - 1
    extreme = sum(
        (polynomial >> (257 * i)) & mask
        for i in range(degree + 1)
        if abs(2 * i - degree) >= threshold
    )
    assert extreme == int(result["tail_assignments"])
