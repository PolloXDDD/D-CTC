import csv
import json
from copy import deepcopy
from fractions import Fraction as F

import pytest

from causality import orders, photons, relay


def saved(name):
    return json.loads((photons.FOLDER / name).read_text())


def test_reproduce_and_count_independently():
    result = photons.summary(*photons.read())
    assert result == saved("scores.json")
    # Independent direct reduction of author strings without row normalization.
    counts = [F(0)] * 4
    with (photons.FOLDER / "photons.csv").open() as f:
        for t in csv.DictReader(f):
            x1, x2, y, z = t["setting"]
            a1, a2, b, c = t["outcome"]
            amount = F(t["probability"])
            if y == b == "0" and x1 == a2:
                counts[0] += amount / 8
            if y == "0" and b == "1" and x2 == a1:
                counts[1] += amount / 8
            if x1 == x2 == "0" and ((b != c) == (y == z == "1")):
                counts[2] += amount / 4
            if x1 == a2 and x2 == a1:
                counts[3] += amount / 16
    assert float(sum(counts[:3])) == result["published_entries"]["VBC"]
    assert float(counts[3]) == result["published_entries"]["joint"]
    assert round(float(sum(counts[:3])), 4) == 1.809
    assert result["error_boxes"]["3"]["VBC"][0] > 1.75
    assert (
        result["error_boxes"]["1"]["joint"][1]
        < 0.5
        < result["error_boxes"]["2"]["joint"][1]
    )


def test_deterministic_strategies_are_forward_and_bounded():
    for (order, _, _), column in zip(orders.KEYS, orders.COLUMNS, strict=True):
        p = [column[i : i + 4] for i in range(0, 16, 4)]
        assert all(sum(row) == 1 for row in p)
        assert sum(p[i][a] for i, a in enumerate((0, 2, 1, 3))) <= 2
        if order == 12:
            for k in [0, 2]:
                assert sum(p[k][:2]) == sum(p[k + 1][:2])
        else:
            for k in [0, 1]:
                assert sum(p[k][::2]) == sum(p[k + 2][::2])


def test_witnesses():
    cert = saved("certificates.json")
    bounds = orders.replay(cert)
    another = orders.replay(orders.build())
    assert another == bounds
    assert all(r["minimum"] < 0.5 < r["maximum"] for r in bounds.values())
    for label, q in orders.targets().items():
        # A change in Alice 2's probabilities with x1 needs order 12.
        lo = max(abs(sum(q[i][::2]) - sum(q[i + 2][::2])) for i in (0, 1))
        hi = 1 - max(abs(sum(q[i][:2]) - sum(q[i + 1][:2])) for i in (0, 2))
        assert bounds[label] == {"minimum": float(lo), "maximum": float(hi)}
    ceiling = relay.verify_all(cert, saved("relay.json"))
    assert ceiling == relay.verify_all(cert, relay.solve())
    assert ceiling["uniform_external_settings"][1] == pytest.approx(
        0.011131016234531447
    )


def test_bad_certificates():
    table = orders.targets()["00"]
    valid = saved("certificates.json")["00"]["minimum"]
    corrupted = deepcopy(valid)
    corrupted["weights"][0][-1] = "-1"
    with pytest.raises(ValueError, match="nonpositive"):
        orders.verify(table, corrupted, 1)
    corrupted = deepcopy(valid)
    corrupted["dual"][0] = "10"
    with pytest.raises(ValueError, match="dual constraint"):
        orders.verify(table, corrupted, 1)
