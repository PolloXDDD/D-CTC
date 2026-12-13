"""Submit one explicitly requested real-device run, or retrieve it by saved ID.

DCTC_KEY_FILE must name an IBM JSON credential outside this repository.
Never call save_account, print provider exceptions, or dump the SDK's model.
"""

import argparse
import contextlib
import hashlib
import json
import logging
import os
import re
import sys
import warnings
from importlib.metadata import version
from pathlib import Path

from qiskit import qasm3, transpile
from qiskit_ibm_runtime import IBMBackend, QiskitRuntimeService, SamplerV2

from .designs import DESIGNS, get_design

ROOT = Path(__file__).resolve().parents[1]


class CheckFailed(Exception):
    pass


def check(condition, label):
    if not condition:
        raise CheckFailed(label)


def echo(*items):
    print(*items, file=sys.__stdout__, flush=True)


def write_json(path, value):
    with path.open("x", encoding="utf-8") as f:
        f.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def connect():
    key_file = Path(os.environ["DCTC_KEY_FILE"]).expanduser().resolve()
    check(not key_file.is_relative_to(ROOT), "keep the key outside this repository")
    key = json.loads(key_file.read_text(encoding="utf-8"))["apikey"]
    check(isinstance(key, str) and key.strip(), "invalid key field")
    svc = QiskitRuntimeService(
        channel="ibm_quantum_platform", token=key, instance="auto"
    )
    return svc


def device(svc, design):
    instances = svc.instances()
    allowed = [i for i in instances if i.get("plan") in ("open", "open plan")]
    check(len(allowed) == 1, "require one identifiable Open Plan")
    backend = svc.backend(design.backend, instance=allowed[0]["crn"])
    check(
        isinstance(backend, IBMBackend)
        and not backend.configuration().simulator
        and backend.name == design.backend,
        "require named IBM QPU",
    )
    check(svc.active_instance() == allowed[0]["crn"], "check instance selection")
    status = backend.status()
    usage = svc.usage()
    remaining = usage.get("usage_remaining_seconds")
    echo(
        backend.name,
        "operational:",
        status.operational,
        "pending:",
        status.pending_jobs,
        "remaining seconds:",
        remaining,
    )
    check(status.operational and status.status_msg == "active", "backend unavailable")
    check(
        isinstance(remaining, (int, float))
        and remaining >= design.max_seconds
        and not usage.get("usage_limit_reached"),
        "quota too low or unknown",
    )
    return backend


def compile_set(name, d, backend):
    compiled, programs, prefixes = {}, {}, {}
    for row in d.conditions:
        q = transpile(
            d.build(*row),
            backend=backend,
            optimization_level=0,
            initial_layout=list(d.layout),
            routing_method="none",
            seed_transpiler=737,
            num_processes=1,
        )
        check(q.num_clbits == len(d.bits), "unexpected bit count")
        if name == "p27":
            basis, sign, seed, setting = row
            rendered = qasm3.dumps(q)
            parts = rendered.split("barrier")
            ports = {
                q.find_bit(g.clbits[0]).index: q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            }
            check(
                ports == {i: d.layout[k] for i, k in enumerate((0, 3, 1, 2))}
                and q.count_ops().get("cz") == 12,
                "rotation test ports or depth",
            )
            check(
                prefixes.setdefault(("source", basis, sign, seed), parts[0]) == parts[0]
                and prefixes.setdefault("readout", parts[-1]) == parts[-1],
                "rotation source or readout changed",
            )
            if setting < 4:
                original = json.loads(
                    (
                        ROOT / "series2" / "data" / "p26-kingston" / "circuits.json"
                    ).read_text()
                )
                check(
                    rendered == original[f"{basis},{sign},{seed},0"],
                    "P26 baseline differs",
                )
            else:
                check(
                    len(parts) == 5
                    and prefixes.setdefault("before", parts[1]) == parts[1]
                    and prefixes.setdefault("after", parts[3]) == parts[3]
                    and prefixes.setdefault(("rotation", setting), parts[2])
                    == parts[2],
                    "rotation test changes outside the pulse",
                )
        if name == "p26":
            basis, sign, seed, arm = row
            ports = {
                q.find_bit(g.clbits[0]).index: q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            }
            check(
                ports == {i: d.layout[k] for i, k in enumerate((0, 3, 1, 2))}
                and q.count_ops().get("cz", 0) == (0 if arm else 12),
                "four-label ports or depth",
            )
            parts = qasm3.dumps(q).split("barrier")
            check(
                len(parts) == 3
                and prefixes.setdefault(("prep", basis, sign, seed), parts[0])
                == parts[0]
                and prefixes.setdefault(("test", arm, seed if arm else -1), parts[1])
                == parts[1]
                and prefixes.setdefault("readout", parts[2]) == parts[2],
                "four-label control leakage",
            )
        if name == "p23":
            k, h, seed, arm = row
            ports = [
                q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            ]
            check(
                ports == [d.layout[0]]
                and q.count_ops().get("cz") == (8 if arm == 2 else 4),
                "phase probe resources",
            )
            parts = qasm3.dumps(q).split("barrier")
            check(
                len(parts) == (4 if arm == 2 else 3)
                and prefixes.setdefault(("source", k, seed), parts[0]) == parts[0]
                and prefixes.setdefault(("interaction", h), parts[1]) == parts[1]
                and prefixes.setdefault(("readout", arm == 1), parts[-1]) == parts[-1],
                "phase probe changed preparation, interaction or final readout",
            )
        if name == "p21":
            stored, target, copy, seed, route, delay = row
            ops = q.count_ops()
            check(
                ops.get("cz", 0) == copy + 3 * int(bool(route))
                and ops.get("measure") == 2,
                "reference gates",
            )
            gates = [g.operation for g in q.data if g.operation.name == "delay"]
            check(
                len(gates) == 3 * delay and all(g.duration == 8192 for g in gates),
                "reference wait",
            )
            parts = qasm3.dumps(q).split("barrier")
            check(
                len(parts) == 4
                and prefixes.setdefault(
                    ("prefix", stored, copy, seed, route, delay), parts[:3]
                )
                == parts[:3]
                and prefixes.setdefault(("source", stored, copy, seed), parts[0])
                == parts[0]
                and parts[3].count("x $") == int(stored != target),
                "reference prefix or inversion changed",
            )
            ports = [
                (q.find_bit(g.qubits[0]).index, q.find_bit(g.clbits[0]).index)
                for g in q.data
                if g.operation.name == "measure"
            ]
            check(ports == [(d.layout[0], 0), (d.layout[1], 1)], "reference ports")
        if name in {"p20", "p20r"}:
            kind, tag, seed, axis, arm = row
            ops = q.count_ops()
            check(
                ops.get("cz") == (1, 7, 4, 7, 1)[arm] and ops.get("measure") == 2,
                "wrong ensemble resources",
            )
            ports = [
                (q.find_bit(g.qubits[0]).index, q.find_bit(g.clbits[0]).index)
                for g in q.data
                if g.operation.name == "measure"
            ]
            check(
                ports == [(d.layout[0], 0), (d.layout[1], 1)], "ensemble readout moved"
            )
            parts = qasm3.dumps(q).split("barrier")
            check(
                len(parts) == 3
                and prefixes.setdefault(("source", kind, tag, seed, axis), parts[0])
                == parts[0]
                and prefixes.setdefault(("interaction", arm), parts[1]) == parts[1]
                and prefixes.setdefault(("readout", axis, arm == 4), parts[2])
                == parts[2],
                "source or interaction changed",
            )
        if name in {"p17", "p18", "p18r"}:
            operators = q.count_ops()
            check(
                operators.get("cz") == 39
                and operators.get("if_else") == 3
                and operators.get("measure") == 9,
                "cycle resources",
            )
            parts = qasm3.dumps(q).split("barrier")
            if name == "p17":
                check(
                    len(parts) == 7
                    and prefixes.setdefault("cycle", parts[-2:]) == parts[-2:],
                    "cycle changed across settings",
                )
            else:
                seed, coding, delay, invert = row
                check(
                    len(parts) == 7 + int(bool(coding or delay))
                    and prefixes.setdefault((seed, coding, delay), parts[:-1])
                    == parts[:-1],
                    "inversion affected prefix",
                )
                check(
                    prefixes.setdefault("cycle", parts[-2]) == parts[-2],
                    "cycle changed",
                )
                check(
                    operators.get("delay", 0) == 6 * delay
                    and all(
                        g.operation.duration == 8192
                        for g in q.data
                        if g.operation.name == "delay"
                    ),
                    "memory delay",
                )
                check(parts[-1].count("x $") == 3 * invert, "inversion changed")
            ports = {
                q.find_bit(g.clbits[0]).index: q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            }
            check(
                [ports[j] for j in range(9)]
                == [d.layout[k] for k in (1, 3, 5, 0, 2, 4, 0, 2, 4)],
                "cycle ports",
            )
        if name in {"p13", "p13r"}:
            seed, h, _, arm = row
            check(
                q.count_ops().get("cz") == (6 if arm < 2 else 3), "emission entanglers"
            )
            ports = [
                q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            ]
            chosen = ((1, 2), (0, 2), (0, 1), (0, 2))[arm]
            check(ports == [d.layout[j] for j in chosen], "emission ports")
            pieces = qasm3.dumps(q).split("barrier")
            prefix = pieces[:-1]
            key = (seed, h, 0 if arm < 2 else arm)
            check(
                len(prefix) == (4 if arm < 2 else 2)
                and prefixes.setdefault(key, prefix) == prefix,
                "probe changed interaction",
            )
        if name == "p10":
            check(
                q.count_ops().get("cz") == 5 and q.count_ops().get("measure") == 2,
                "probe gate mismatch",
            )
            ports = [
                q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            ]
            check(
                ports == [d.layout[1], d.layout[0 if row[4] == 2 else 2]],
                "probe verification port",
            )
            if row[4] in (0, 2):
                segments = qasm3.dumps(q).split("barrier")
                check(
                    len(segments) == 5
                    and prefixes.setdefault((row[0], row[2], row[3]), segments[:3])
                    == segments[:3],
                    "late drive in probe prefix",
                )
                check("sx " in segments[3], "late drive removed")
        if name in {"p09", "p11", "p11r"}:
            check(
                q.count_ops().get("cz") == (9 if row[3] == 2 else 5),
                "coherent exchange count",
            )
            ports = [
                q.find_bit(g.qubits[0]).index
                for g in q.data
                if g.operation.name == "measure"
            ]
            check(
                ports == [d.layout[1], d.layout[2 if row[3] == 0 else 0]],
                "wrong memory ports",
            )
            before = qasm3.dumps(q).split("barrier", 2)[:2]
            check(
                prefixes.setdefault(row[2], before) == before, "variable memory prefix"
            )
        if name == "p08":
            check(
                q.count_ops().get("cz") == 3 and q.count_ops().get("if_else") == 1,
                "late coin routing",
            )
            common = qasm3.dumps(q).split("if (", 1)
            check(
                len(common) == 2
                and prefixes.setdefault(("coin", *row[:2]), common[0]) == common[0],
                "inconsistent prefix through both coin reads",
            )
        if name == "p07":
            check(
                q.count_ops().get("if_else", 0) == (0 if row[4] == 2 else 2)
                and q.count_ops().get("cz") == (5 if row[4] == 0 else 2),
                "teleport controls",
            )
        if name in {"p06a", "p06b"}:
            check(
                q.count_ops().get("delay") == 8
                and q.count_ops().get("cz", 0) == (0 if name == "p06a" else 24),
                "temporal interaction changed",
            )
            check(
                all(
                    g.operation.duration == 16 * (row[0] + 1)
                    for g in q.data
                    if g.operation.name == "delay"
                ),
                "temporal tag changed",
            )
        if name in {"p05", "p05r"}:
            check(
                q.count_ops().get("measure") == 2
                and q.count_ops().get("cz") == (3 if row[3] < 2 else 1),
                "parity path gates",
            )
            check(
                all(
                    q.find_bit(g.qubits[0]).index != d.layout[2]
                    for g in q.data
                    if g.operation.name == "measure"
                ),
                "return port must remain unmeasured",
            )
            if row[3] < 2:
                suffix = qasm3.dumps(q).split("barrier", 1)[1]
                check(
                    prefixes.setdefault("parity", suffix) == suffix,
                    "setting became visible in decoder",
                )
        if name == "p03":
            check(
                q.count_ops().get("measure") == 1
                and q.count_ops().get("cz", 0) == (5 if row[3] != 2 else 0),
                "check coherent entanglers and readout",
            )
            last = q.data[-1]
            check(
                last.operation.name == "measure"
                and q.find_bit(last.qubits[0]).index == d.layout[0],
                "unexpected measured port",
            )
            suffix = qasm3.dumps(q).split("barrier", 1)[1]
            check(
                prefixes.setdefault(row[1:], suffix) == suffix,
                "label in analysis suffix",
            )
        if name == "p02" or (name == "p04" and row[3] == 2):
            branches = [g.operation for g in q.data if g.operation.name == "if_else"]
            check(
                len(branches) == 1
                and len(branches[0].blocks) == 2
                and all(b.count_ops().get("cz") == 3 for b in branches[0].blocks),
                "expected both conditional SWAPs",
            )
        if name == "p01":
            check(q.count_ops().get("cz") == 3, "SWAP was changed")
        if name == "p04" and row[3] != 2:
            check(
                q.count_ops().get("cz", 0) == (0 if row[3] == 0 else 3),
                "static exchange mismatch",
            )
            check(
                q.count_ops().get("delay", 0) == (3 if row[3] == 3 else 0),
                "delay mismatch",
            )
        if name in {"p01", "p02", "p04", "p07", "p08"}:
            prefix = []
            for gate in q.data:
                prefix.append(
                    (
                        gate.operation.name,
                        [q.find_bit(w).index for w in gate.qubits],
                        [q.find_bit(w).index for w in gate.clbits],
                    )
                )
                if gate.operation.name == "measure":
                    break
            check(prefixes.setdefault(row[0], prefix) == prefix, "inconsistent prefix")
            check(prefix[-1] == ("measure", [d.layout[0]], [0]), "early read moved")
        compiled[row] = q
        programs[",".join(map(str, row))] = qasm3.dumps(q)
    return compiled, programs


def submit(name, d, folder, svc):
    check(not folder.exists(), "use a new run name or fetch a saved job")
    backend = device(svc, d)
    if name == "p27":
        check(
            svc.usage().get("usage_remaining_seconds", 0) >= 10,
            "preserve margin for P27",
        )
    if name == "p26":
        check(
            svc.usage().get("usage_remaining_seconds", 0) >= 14,
            "preserve margin for P26",
        )
    circuits, programs = compile_set(name, d, backend)
    rows = list(d.schedule())
    pubs = [circuits[tuple(row[k] for k in d.labels)] for row in rows]
    tag = "dctc-" + folder.name
    options = {
        "max_execution_time": d.max_seconds,
        "environment": {"job_tags": [tag]},
        "execution": {"init_qubits": True, "meas_type": "classified"},
        "twirling": {"enable_gates": False, "enable_measure": False},
        "dynamical_decoupling": {"enable": False},
    }
    manifest = {
        "protocol": name,
        "provider": "IBM Quantum",
        "backend": backend.name,
        "layout": d.layout,
        "shots_per_pub": d.shots,
        "bits_low_to_high": d.bits,
        "circuit_key": d.labels,
        "shuffle_seed": d.seed,
        "schedule": rows,
        "options": options,
        "versions": {p: version(p) for p in ("qiskit", "qiskit-ibm-runtime")},
    }
    props = backend.properties()
    manifest["device_snapshot"] = {
        "dt_seconds": backend.dt,
        "calibration_time": props.last_update_date.isoformat(),
        "qubits": {
            str(i): {
                "T1_seconds": props.t1(i),
                "T2_seconds": props.t2(i),
                "readout_error": props.readout_error(i),
            }
            for i in d.layout
        },
    }
    sampler = SamplerV2(mode=backend, options=options)
    folder.mkdir(parents=True)
    write_json(folder / "circuits.json", programs)
    write_json(folder / "manifest.json", manifest)
    echo("Submitting", len(pubs), "PUBs with", d.shots, "shots each")
    job = sampler.run(pubs, shots=d.shots)
    job_id = job.job_id()
    check(re.fullmatch("[a-z0-9]{16,30}", job_id), "unexpected job id format")
    write_json(folder / "job.json", {"job_id": job_id})
    echo("job", job_id, "on", backend.name)


def fetch(name, d, folder, svc):
    manifest = json.loads((folder / "manifest.json").read_text())
    job_id = json.loads((folder / "job.json").read_text())["job_id"]
    check(
        manifest["protocol"] == name and manifest["schedule"] == list(d.schedule()),
        "saved schedule disagrees with design",
    )
    job = svc.job(job_id)
    echo("job", job_id, job.status())
    check(
        job.backend().name == manifest["backend"]
        and manifest["options"]["environment"]["job_tags"][0] in job.tags,
        "job mismatch",
    )
    r = job.result(timeout=900, poll_interval=8)
    check(len(r) == len(manifest["schedule"]), "missing PUB")
    records = []
    for i, pub in enumerate(r):
        data = pub.data.c
        check(
            data.num_bits == len(d.bits) and data.num_shots == d.shots, "result shape"
        )
        records.append({"pub": i, "bitstrings": data.get_bitstrings()})
    raw = "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in records)
    raw_path = folder / "shots.jsonl"
    if raw_path.exists():
        check(raw_path.read_text() == raw, "raw data changed")
    else:
        with raw_path.open("x") as f:
            f.write(raw)
    summary = {
        "job_id": job_id,
        "status": str(job.status()),
        "backend": job.backend().name,
        "shots": len(r) * d.shots,
        "sha256_shots": hashlib.sha256(raw.encode()).hexdigest(),
        "created": job.creation_date.isoformat(),
        "usage_seconds": job.usage(),
    }
    if not (folder / "receipt.json").exists():
        write_json(folder / "receipt.json", summary)
    echo(summary)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["submit", "fetch", "check"])
    p.add_argument("protocol", choices=[*DESIGNS, "p06b"])
    p.add_argument("--run", required=True, help="unique public run label")
    args = p.parse_args()
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    with (
        open(os.devnull, "w") as sink,
        contextlib.redirect_stdout(sink),
        contextlib.redirect_stderr(sink),
    ):
        try:
            check(re.fullmatch("[a-z][a-z0-9-]{2,38}", args.run), "invalid run label")
            store = (
                ROOT / "series2" / "data"
                if args.protocol
                in {
                    "p13",
                    "p13r",
                    "p17",
                    "p18",
                    "p18r",
                    "p20",
                    "p20r",
                    "p21",
                    "p23",
                    "p26",
                    "p27",
                }
                else ROOT / "results"
            )
            folder = store / args.run
            d = get_design(args.protocol)
            svc = connect()
            if args.action == "submit":
                submit(args.protocol, d, folder, svc)
            elif args.action == "check":
                compile_set(args.protocol, d, device(svc, d))
                echo("compiled; nothing submitted")
            else:
                fetch(args.protocol, d, folder, svc)
        except CheckFailed as exc:
            echo("Stopped:", str(exc))
            return 2
        except Exception as exc:  # noqa: BLE001 - never expose SDK exception strings
            tb = exc.__traceback__
            frames = []
            while tb:
                f = tb.tb_frame
                frames.append(
                    (Path(f.f_code.co_filename).name, f.f_code.co_name, tb.tb_lineno)
                )
                tb = tb.tb_next
            echo("Operation failed, details withheld:", type(exc).__name__, frames[-6:])
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
