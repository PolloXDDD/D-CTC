"""P22. Live Unix message routes with a late, external interruption."""

import argparse
import os
import resource
import socket
import subprocess
import time
from contextlib import ExitStack
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import requests
from cryptography.exceptions import InvalidSignature

from dctc.beacon import ROOT, release, require

from .memory import DATA, load, now, save, track
from .packet_stats import summarize
from .sources import PULSES, N, clock, download, verify_sources


def transform(word, setting):
    """One physical-message response, without a fixed-point search or second pass."""
    parity = (word >> 1) ^ (word & 1)
    return setting ^ (3 * parity)


def ports(stack, count):
    require(
        resource.getrlimit(resource.RLIMIT_NOFILE)[0] >= 4 * count + 128,
        "need more open file descriptors",
    )
    sessions = []
    for _ in range(count):
        ends = (
            *socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET),
            *socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET),
        )
        for end in ends:
            stack.enter_context(end)
            end.settimeout(2.0)
        sessions.append(ends)
    return sessions


def identity(channels):
    entries = []
    for session in channels:
        for endpoint in session:
            st = os.fstat(endpoint.fileno())
            entries.append((st.st_dev, st.st_ino))
    require(
        len(entries) == 4 * len(channels) == len(set(entries)),
        "descriptor identity collision",
    )
    return sha256(repr(entries).encode()).hexdigest()


def handshake(sender, listener):
    t = time.perf_counter_ns()
    for _ in range(4):
        sender.sendall(b"q")
        require(listener.recv(2) == b"q", "early outward")
        listener.sendall(b"a")
        require(sender.recv(2) == b"a", "early response")
    return time.perf_counter_ns() - t


def label(timings):
    a, b, c, d = timings
    return 2 * int(b > a) + int(d > c)


def early(channels):
    start = now()
    info = {"allocated_utc": start, "endpoints_hash": identity(channels)}
    records = []
    for a, b, spare, peer in channels:
        times = [handshake(a, b) for _ in range(4)]
        y = label(times)
        a.sendall(bytes([y]))
        spare.sendall(b"p")
        records.append([y, *times])
    return {**info, "queued_utc": now(), "rows": records}


def intervene(channels, choices):
    before = identity(channels)
    started = now()
    rows = []
    for (orig, remote, spare, alternate), (route, z) in zip(
        channels, choices, strict=True
    ):
        data = remote.recv(2)
        token = alternate.recv(2)
        require(
            len(data) == 1 and data[0] < 4 and token == b"p", "outbound verification"
        )
        # Only the chosen return direction is open. Both observed data and EOF are retained.
        in_end, out_end, cut_receiver, cut_sender = (
            (orig, remote, spare, alternate)
            if route
            else (spare, alternate, orig, remote)
        )
        cut_sender.shutdown(socket.SHUT_WR)
        y = data[0]
        code = transform(y, z)
        tick = time.perf_counter_ns()
        out_end.sendall(bytes([code]))
        response = in_end.recv(2)
        latency = time.perf_counter_ns() - tick
        silent = cut_receiver.recv(2)
        rows.append([y, route, z, code, response.hex(), silent.hex(), latency])
    return {
        "before_hash": before,
        "after_hash": identity(channels),
        "started_utc": started,
        "finished_utc": now(),
        "rows": rows,
    }


def study(original, push, choices, late):
    require(
        len(original["rows"]) == len(late["rows"]) == len(choices) == N, "sample count"
    )
    require(
        original["endpoints_hash"] == late["before_hash"] == late["after_hash"],
        "port identity",
    )
    moment = datetime.fromisoformat
    first, rd = clock(push)
    require(
        moment(original["allocated_utc"])
        <= moment(original["queued_utc"])
        <= moment(push["timestamp"])
        < first
        and release(rd + 2 * PULSES - 1)
        <= moment(late["started_utc"])
        <= moment(late["finished_utc"]),
        "time order",
    )
    checks = {
        "stored_word": 0,
        "route_and_mask": 0,
        "response": 0,
        "silent_path": 0,
        "clock_positive": 0,
    }
    triples = []
    for row, cond, record in zip(original["rows"], choices, late["rows"], strict=True):
        committed, *durations = row
        y, r, z, f, reply, silent, latency = record
        require(
            0 <= committed < 4
            and all(x > 0 for x in durations)
            and label(durations) == committed,
            "label mismatch",
        )
        checks["stored_word"] += int(y == committed)
        checks["route_and_mask"] += int((r, z) == cond)
        checks["response"] += int(
            transform(committed, cond[1]) == f and reply == bytes([f]).hex()
        )
        checks["silent_path"] += int(silent == "")
        checks["clock_positive"] += int(latency > 0)
        triples.append((committed, *cond))
    return {
        "checks": checks,
        "checks_passed": all(x == N for x in checks.values()),
        "seconds_between_queue_and_reply": (
            moment(late["started_utc"]) - moment(original["queued_utc"])
        ).total_seconds(),
        "first_round": rd,
        "first_nist": first.isoformat(),
        **summarize(triples),
    }


def verify(folder, git=False):
    path = folder / "early.json"
    push = load(folder / "push.json")
    if git:
        obj = push["after"] + ":" + path.relative_to(ROOT).as_posix()
        require(
            subprocess.check_output(["git", "cat-file", "blob", obj], cwd=ROOT)
            == path.read_bytes(),
            "original publication",
        )
    choices = verify_sources(push, load(folder / "pulses.json"))
    analysis = study(load(path), push, choices, load(folder / "late.json"))
    require(analysis == load(folder / "analysis.json"), "record changed")
    return analysis


def acquire(folder):
    require(not folder.exists(), "choose a fresh output name")
    folder.mkdir()
    with ExitStack() as stack:
        channels = ports(stack, N)
        path = folder / "early.json"
        first = early(channels)
        save(path, first)
        print(
            "Outbound data queued. Publish",
            path.relative_to(ROOT),
            sha256(path.read_bytes()).hexdigest(),
            flush=True,
        )
        while True:
            oid = input("Commit ID of first public record: ").strip()
            try:
                push = track(path, oid)
                break
            except (
                requests.RequestException,
                ValueError,
                KeyError,
                subprocess.CalledProcessError,
                InvalidSignature,
            ) as exc:
                print("Check the public record again", type(exc).__name__, flush=True)
        save(folder / "push.json", push)
        start, rd = clock(push)
        print(
            "UTC first",
            start,
            "last",
            release(rd + 2 * PULSES - 1),
            "drand",
            rd,
            rd + 2 * PULSES - 1,
            flush=True,
        )
        while True:
            input(
                "After the last planned release press Enter. Only these pulses are allowed. "
            )
            try:
                external = download(push)
                choices = verify_sources(push, external)
                break
            except (
                requests.RequestException,
                ValueError,
                KeyError,
                subprocess.CalledProcessError,
                InvalidSignature,
            ) as exc:
                print(
                    "No substitution. Retry the same records.",
                    type(exc).__name__,
                    flush=True,
                )
        save(folder / "pulses.json", external)
        require(identity(channels) == first["endpoints_hash"], "port identity changed")
        result = intervene(channels, choices)
        save(folder / "late.json", result)
        report = study(first, push, choices, result)
        save(folder / "analysis.json", report)
        print("Returned", len(result["rows"]), "checks", report["checks"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["acquire", "verify"])
    parser.add_argument("--run", default="p22-first")
    parser.add_argument("--git", action="store_true")
    a = parser.parse_args()
    require(Path(a.run).name == a.run and a.run.startswith("p22-"), "run label")
    root = DATA / a.run
    if a.action == "acquire":
        acquire(root)
    else:
        print(verify(root, a.git))
