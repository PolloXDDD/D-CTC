"""Checks that tables, IBM audit records, and evidence files agree."""

import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path

import pytest

from dctc.chronology import exported, run_table
from dctc.counts import write_counts
from dctc.exchange_check import exchange_check
from dctc.sensitivity import family

RESULTS = Path(__file__).resolve().parents[1] / "results"


def test_job_index_and_audit_trail():
    table = run_table()
    assert exported(table) == (RESULTS / "jobs.csv").read_text()
    assert len({r["job_id"] for r in table}) == 14
    assert sum(r["shots"] for r in table) == 517376
    assert sum(r["circuit_instances"] for r in table) == 4400
    assert sum(r["qpu_seconds"] for r in table) == 176
    for row in table:
        folder = RESULTS / row["run"]
        assert (
            row["sha256"]
            == hashlib.sha256((folder / "shots.jsonl").read_bytes()).hexdigest()
        )
        timeline = json.loads((folder / "timing.json").read_text())
        assert len(timeline) == 1
        span = timeline[0]
        assert span["unit_items"] and span["pubs"] == list(
            range(row["circuit_instances"])
        )
        dates = [
            row["plan_pushed_utc"],
            row["submitted_utc"],
            row["running_utc"],
            span["start_utc"],
            span["stop_utc"],
            row["finished_utc"],
        ]
        times = [datetime.fromisoformat(d) for d in dates]
        assert times == sorted(set(times))


def test_aggregated_counts():
    stream = io.StringIO()
    write_counts(stream)
    assert stream.getvalue() == (RESULTS / "counts.csv").read_text()
    stream.seek(0)
    assert sum(int(row["count"]) for row in csv.DictReader(stream)) == 517376


def test_exploratory_results():
    diagnostic = json.loads((RESULTS / "p09-fez/diagnostic.json").read_text())
    calculated = exchange_check()
    for k, record in diagnostic.items():
        assert record["ideal"] == pytest.approx(calculated[k]["ideal"], abs=1e-12)
        for name in ("normalized_by_block", "residual_from_endpoints"):
            for key, val in record[name].items():
                assert val == pytest.approx(calculated[k][name][key], abs=1e-12)
    with (RESULTS / "sensitivity.csv").open() as f:
        for archived, current in zip(csv.DictReader(f), family(), strict=True):
            for key, val in current.items():
                if isinstance(val, str):
                    assert val == archived[key]
                else:
                    assert float(archived[key]) == pytest.approx(val, abs=1e-11)


def test_temporal_order_on_independent_clocks():
    t = json.loads((RESULTS / "p06-challenge.json").read_text())
    early = json.loads((RESULTS / "p06-early/timing.json").read_text())[0]["stop_utc"]
    late = json.loads((RESULTS / "p06-late/timing.json").read_text())[0]["start_utc"]
    from dctc.beacon import release

    a = datetime.fromisoformat(early)
    b = datetime.fromisoformat(t["github_push"]["timestamp"])
    c = release(t["beacon"]["round"])
    d = datetime.fromisoformat(late)
    assert a < b < c < d
    assert (c - b).total_seconds() == 105
