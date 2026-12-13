"""Read-only comparison of IBM's stored inputs and results against public files."""

import argparse
import contextlib
import hashlib
import json
import logging
import os
import warnings
from datetime import UTC, datetime

from qiskit import qasm3

from .hardware import ROOT, check, connect, echo, write_json


def audit_job(svc, folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    rec = json.loads((folder / "receipt.json").read_text())
    circuits = json.loads((folder / "circuits.json").read_text())
    job = svc.job(rec["job_id"])
    check(
        job.backend().name == manifest["backend"]
        and not job.backend().configuration().simulator,
        "hardware mismatch",
    )
    check(
        job.status() == "DONE"
        and manifest["options"]["environment"]["job_tags"][0] in job.tags,
        "job not matched",
    )
    qp = job.inputs["quantum_program"]
    check(
        qp.shots == manifest["shots_per_pub"] and qp.meas_level == "classified",
        "shot count or type",
    )
    for row, item in zip(manifest["schedule"], qp.items, strict=True):
        key = ",".join(str(row[name]) for name in manifest["circuit_key"])
        check(circuits[key] == qasm3.dumps(item.circuit), "QASM mismatch")
    result = job.result()
    timing = []
    for chunk in result.metadata["executor"].chunk_timing:
        timing.append(
            {
                "start_utc": chunk.start.astimezone(UTC).isoformat(),
                "stop_utc": chunk.stop.astimezone(UTC).isoformat(),
                "pubs": [int(part.idx_item) for part in chunk.parts],
                "unit_items": all(part.size == 1 for part in chunk.parts),
            }
        )
    encoded = "".join(
        json.dumps(
            {"pub": i, "bitstrings": p.data.c.get_bitstrings()}, separators=(",", ":")
        )
        + "\n"
        for i, p in enumerate(result)
    ).encode()
    check(
        encoded == (folder / "shots.jsonl").read_bytes(), "re-fetched results disagree"
    )
    digest = hashlib.sha256(encoded).hexdigest()
    check(digest == rec["sha256_shots"], "receipt mismatch")
    m = job.metrics()
    times = {
        k: datetime.fromisoformat(m["timestamps"][k]).astimezone(UTC).isoformat()
        for k in ("created", "running", "finished")
    }
    use = m["usage"]
    check(
        use["status"] != "pending"
        and isinstance(use["qpu_charge_time_seconds"], (int, float)),
        "usage unresolved",
    )
    return {
        "job_id": rec["job_id"],
        "QASM_matches": len(qp.items),
        "sha256_refetched": digest,
        "QPU_charge_seconds": use["qpu_charge_time_seconds"],
        "timestamps_utc": times,
    }, timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--second-series",
        action="store_true",
        help="Audit the second series of hardware runs",
    )
    opts = parser.parse_args()
    data = ROOT / "series2" / "data" if opts.second_series else ROOT / "results"
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    with (
        open(os.devnull, "w") as sink,
        contextlib.redirect_stdout(sink),
        contextlib.redirect_stderr(sink),
    ):
        try:
            svc = connect()
            for receipt in sorted(data.glob("*/receipt.json")):
                folder = receipt.parent
                report, timing = audit_job(svc, folder)
                time_path = folder / "timing.json"
                if time_path.exists():
                    check(timing == json.loads(time_path.read_text()), "timing changed")
                else:
                    write_json(time_path, timing)
                ids = [i for chunk in timing for i in chunk["pubs"]]
                echo(
                    folder.name,
                    "chunks",
                    len(timing),
                    "in manifest order",
                    ids == list(range(report["QASM_matches"])),
                )
                dest = folder / "audit.json"
                if dest.exists():
                    check(
                        report == json.loads(dest.read_text()), "audit result changed"
                    )
                else:
                    write_json(dest, report)
                echo(
                    folder.name,
                    report["QASM_matches"],
                    "circuits and raw shots reverified",
                    report["QPU_charge_seconds"],
                    "s",
                )
        except Exception as exc:  # noqa: BLE001 - suppress all SDK messages
            tb = exc.__traceback__
            while tb.tb_next:
                tb = tb.tb_next
            echo(
                "Read-only audit stopped",
                type(exc).__name__,
                tb.tb_frame.f_code.co_name,
                tb.tb_lineno,
            )
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
