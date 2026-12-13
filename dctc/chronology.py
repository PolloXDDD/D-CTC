"""Public evidence of protocol publication and provider execution time."""

import csv
import io
import json
import subprocess
from datetime import datetime
from pathlib import Path

from .beacon import ACTIVITY, request_json
from .evidence import require

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
JOBS = RESULTS / "jobs.csv"


def exported(rows):
    stream = io.StringIO()
    out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return stream.getvalue()


def run_table():
    # GitHub activity may expire. Use archived fields when present.
    if JOBS.exists():
        with JOBS.open() as f:
            events = {
                r["run"]: {
                    "timestamp": r["plan_pushed_utc"],
                    "after": r["plan_commit"],
                    "id": r["push_event"],
                }
                for r in csv.DictReader(f)
            }
    else:
        activity = request_json(
            ACTIVITY, params={"activity_type": "push", "per_page": 100}
        )
        remote = {e["after"]: e for e in activity if e["ref"] == "refs/heads/main"}
        events = {}
        for run in sorted(RESULTS.glob("*/audit.json")):
            protocol_number = run.parent.name[1:3]
            protocol = next((ROOT / "protocols").glob(protocol_number + "-*.md"))
            oid = subprocess.check_output(
                ["git", "log", "--diff-filter=A", "--format=%H", "--", str(protocol)],
                cwd=ROOT,
                text=True,
            ).strip()
            events[run.parent.name] = remote[oid]
    rows = []
    for run, event in sorted(events.items()):
        folder = RESULTS / run
        receipt = json.loads((folder / "receipt.json").read_text())
        audit = json.loads((folder / "audit.json").read_text())
        times = audit["timestamps_utc"]
        require(
            datetime.fromisoformat(event["timestamp"])
            < datetime.fromisoformat(times["created"]),
            "plan postdates submission",
        )
        require(
            receipt["sha256_shots"] == audit["sha256_refetched"],
            "provider digest mismatch",
        )
        require(receipt["job_id"] == audit["job_id"], "provider job mismatch")
        rows.append(
            {
                "run": run,
                "backend": receipt["backend"],
                "job_id": receipt["job_id"],
                "shots": receipt["shots"],
                "circuit_instances": audit["QASM_matches"],
                "qpu_seconds": audit["QPU_charge_seconds"],
                "plan_commit": event["after"],
                "plan_pushed_utc": event["timestamp"],
                "push_event": event["id"],
                "submitted_utc": times["created"],
                "running_utc": times["running"],
                "finished_utc": times["finished"],
                "sha256": receipt["sha256_shots"],
            }
        )
    return rows


if __name__ == "__main__":
    print(exported(run_table()), end="")
