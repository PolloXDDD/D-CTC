"""Second decoder and rejection of corrupted count cells. No network or hardware."""

import csv
from fractions import Fraction

import pytest

from dctc.recount import R, read_archive, verify


def test_rational_recount():
    answers = verify()
    assert len(answers) == 14
    assert answers["p01-fez"] == ("A_vs_w", Fraction(-1, 16384))
    assert answers["p06-early"][1] == Fraction(8211 * 2 - 16384, 16384)
    assert answers["p06-late"][1] == Fraction(16061 * 2 - 16384, 16384)
    assert answers["p10-marrakesh"] == ("weak_X", Fraction(-1, 768))


@pytest.mark.parametrize(
    ("field", "val", "message"),
    [
        ("count", "0", "bad count"),
        ("register_high_to_low", "AFLR", "bit order"),
        ("r", "0", "setting"),
    ],
)
def test_bad_count_cell(field, val, message):
    with (R / "jobs.csv").open() as f:
        job = next(csv.DictReader(f))
    with (R / "counts.csv").open() as f:
        first = next(csv.DictReader(f))
    first[field] = val
    with pytest.raises(ValueError, match=message):
        next(read_archive(job, [first], False))
