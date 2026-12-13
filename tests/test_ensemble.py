import json

import pytest

from dctc.analyze import analyze
from series2.jobs import DATA, source
from series2.refaudit import both


@pytest.mark.parametrize("name", ["p20-kingston-v2", "p20r-fez"])
def test_physical_ensemble(name):
    folder = DATA / name
    stats = source(folder / "analysis.json")
    recomputed = json.loads(analyze(folder))
    for key, row in stats["stats"].items():
        for attr, value in row.items():
            assert recomputed["stats"][key][attr] == pytest.approx(value, abs=1e-10)
    assert recomputed["controls"] == stats["controls"] and all(
        stats["controls"].values()
    )
    raw = (folder / "shots.jsonl").read_text().splitlines()
    manifest = source(folder / "manifest.json")
    assert len(raw) == 960 == len(manifest["schedule"])
    bits = 0
    totals = [[0, 0] for _ in range(8)]
    for line, row in zip(raw, manifest["schedule"], strict=True):
        words = json.loads(line)["bitstrings"]
        assert len(words) == 48
        bits += len(words)
        if row["arm"] == 2:
            totals[row["block"]][row["kind"]] += sum(
                1 if w in ("00", "11") else -1 for w in words
            )
    assert bits == 46080
    manual = [(p - b) / (12 * 48) for p, b in totals]
    assert stats["stats"]["full_gap"]["blocks"] == pytest.approx(manual)
    assert source(folder / "audit.json")["QASM_matches"] == len(raw)
    assert len(source(folder / "circuits.json")) == 120


def test_failed_packing_and_recovery():
    failed = DATA / "p20-kingston"
    recovery = DATA / "p20-kingston-v2"
    f = source(failed / "failure.json")
    assert f["error_code"] == 1520 and f["shots_returned"] == 0
    assert not (failed / "shots.jsonl").exists()
    assert (failed / "circuits.json").read_bytes() == (
        recovery / "circuits.json"
    ).read_bytes()
    ma, mb = [source(d / "manifest.json") for d in (failed, recovery)]
    assert ma["schedule"][:960] == mb["schedule"]
    assert len(ma["schedule"]) == 1440
    assert (
        len(ma["schedule"]) * ma["shots_per_pub"]
        == len(mb["schedule"]) * mb["shots_per_pub"]
        == 46080
    )


def test_reference_tally():
    checked = both()
    stored = source(DATA / "p20-reference.json")
    for name, d in checked.items():
        for bit in ("0", "1"):
            assert d[bit]["errors"] == stored[name][bit]["errors"]
            assert d[bit]["total"] == stored[name][bit]["total"] == 9216
        for key in ("mean", "lo", "hi", "blocks"):
            assert d["error_asymmetry"][key] == pytest.approx(
                stored[name]["error_asymmetry"][key]
            )


def test_independent_reference_targets():
    folder = DATA / "p21-kingston"
    result = source(folder / "analysis.json")
    data = json.loads(analyze(folder))
    assert result["controls_pass"] and result["original_scale_repeated"]
    assert data["favored"] == result["favored"] == "final_label"
    for key, q in data["stats"].items():
        for attr, v in q.items():
            assert result["stats"][key][attr] == pytest.approx(v)
    counter = {}
    for row, line in zip(
        source(folder / "manifest.json")["schedule"],
        (folder / "shots.jsonl").read_text().splitlines(),
        strict=True,
    ):
        if row["route"] == 2:
            continue
        key = row["stored"], row["target"], row["delay"]
        stats = counter.setdefault(key, [0, 0])
        for word in json.loads(line)["bitstrings"]:
            stats[0] += int(word[-1]) != row["target"]
            stats[1] += 1
    assert len(counter) == 8
    for (b, t, d), (errors, n) in counter.items():
        assert n == 3072
        assert data["stats"][f"direct_d{d}_{b}{t}"]["mean"] == pytest.approx(errors / n)
    for d in (0, 1):
        a, b, c, e = (
            counter[u, v, d][0] / 3072 for u, v in [(0, 0), (0, 1), (1, 0), (1, 1)]
        )
        assert data["stats"][f"direct_d{d}_detector"]["mean"] == pytest.approx(
            (b + e - c - a) / 2
        )
        assert data["stats"][f"direct_d{d}_storage"]["mean"] == pytest.approx(
            (c + e - b - a) / 2
        )
