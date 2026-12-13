from datetime import datetime
from itertools import product

from classical import alias
from classical.alias_recount import ROOT, bit


def test_registered_lead():
    push = alias.load(ROOT / "push.json")
    first, round_ = alias.clock(push)
    assert round_ == 6725684
    assert (first - datetime.fromisoformat(push["timestamp"])).total_seconds() == 219
    early = alias.load(ROOT / "early.json")
    assert len(early["early"]) == 2048
    assert all(v in range(8) for v in early["early"])
    assert early["source_sha256"] == alias.h((ROOT.parents[1] / "alias.c").read_bytes())


def test_low_bit_recurrence():
    for x, z in product(range(8), range(4)):
        transport = x + (x & 6) + 1 + 2 * z
        assert transport % 2 != x % 2
        even, odd = (2 - 2 * z) % 8, (5 - 2 * z) % 8
        assert (x in {even, odd}) == (
            (transport + (transport & 6) + 1 + 2 * z) % 8 == x
        )
        assert (2 * even + 1 + 2 * z) % 8 == odd
        assert (2 * odd + 2 * z) % 8 == even


def test_public_byte_order():
    records = alias.load(alias.ROOT / "series2" / "data" / "p22-first" / "pulses.json")
    for p in records["nist"]:
        v = bytes.fromhex(p["outputValue"])
        for k in (0, 255, 256, 511):
            assert bit(v, k) == (int(p["outputValue"], 16) >> (511 - k)) & 1
