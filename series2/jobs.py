"""Build a common IBM job index, without changing any first-series records."""

import csv
import io
import json
from datetime import datetime
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "series2" / "data"
PLAN = {
    "p27": "371540a00ae4ac7e9aee4bd8e9e8235a754c83c1",
    "p26": "66b196793ce9d21b619ecf07f9a2acf606a8e793",
    "p23": "03feed77af6baa27a0e167aaf90949bd9395add8",
    "p21": "ac042074128d840c3abfc939d38db8f088be0c44",
    "p20": "94b3f1f6b150754db9954c2747a533129e7c14fb",
    "p18": "ddb80c596b285f993a5a045f508f3bd35fe0a86e",
    "p17": "ba0802c21324963c9a48f418aecfb824bce57a8a",
    "p13": "9547ff4c7b1818c0522c3db5a4cba4e78f52aeb3",
}


def source(path):
    return json.loads(path.read_text())


def combined():
    with (ROOT / "results" / "jobs.csv").open() as file:
        rows = [
            {"series": 1, "folder": "results/" + r["run"], **r}
            for r in csv.DictReader(file)
        ]
    plans = {r["after"]: r for r in source(DATA / "activity.json")}
    for path in sorted(DATA.glob("p*/audit.json")):
        folder = path.parent
        audit = source(path)
        job = source(folder / "receipt.json")
        plan = plans[PLAN[folder.name[:3]]]
        times = audit["timestamps_utc"]
        if datetime.fromisoformat(plan["timestamp"]) >= datetime.fromisoformat(
            times["created"]
        ):
            raise ValueError("plan published after acquisition")
        if (
            audit["job_id"] != job["job_id"]
            or audit["sha256_refetched"] != job["sha256_shots"]
        ):
            raise ValueError("provider record mismatch")
        rows.append(
            {
                "series": 2,
                "folder": folder.relative_to(ROOT).as_posix(),
                "run": folder.name,
                "backend": job["backend"],
                "job_id": job["job_id"],
                "shots": job["shots"],
                "circuit_instances": audit["QASM_matches"],
                "qpu_seconds": audit["QPU_charge_seconds"],
                "plan_commit": plan["after"],
                "plan_pushed_utc": plan["timestamp"],
                "push_event": plan["id"],
                "submitted_utc": times["created"],
                "running_utc": times["running"],
                "finished_utc": times["finished"],
                "sha256": job["sha256_shots"],
            }
        )
    if len({r["job_id"] for r in rows}) != len(rows):
        raise ValueError("multiple records for the same job")
    for row in rows:
        if (
            sha256((ROOT / row["folder"] / "shots.jsonl").read_bytes()).hexdigest()
            != row["sha256"]
        ):
            raise ValueError("modified bit record")
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


if __name__ == "__main__":
    print(combined(), end="")
