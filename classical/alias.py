"""P28. Keep two real memory objects mapped under two names each across public choices."""

import argparse
import ctypes as ct
import mmap
import os
import subprocess
import time
from contextlib import ExitStack
from datetime import datetime
from hashlib import sha256, sha512
from itertools import pairwise
from pathlib import Path

import requests
from cryptography.exceptions import InvalidSignature

from dctc.beacon import ROOT, release, require
from series2.memory import load, now, save, track
from series2.sources import PULSES, N, clock, download, verify_sources

BASE = ROOT / "classical" / "data"
STRIDE = 64
LENGTH = N * STRIDE


def h(body):
    return sha256(body).hexdigest()


def address(view):
    return ct.addressof(ct.c_ubyte.from_buffer(view))


def identity(files, views):
    locs = [address(v) for v in views]
    ids = [(os.fstat(fd).st_dev, os.fstat(fd).st_ino) for fd in files]
    require(len(set(locs)) == 4 and len(set(ids)) == 2, "distinct locations and files")
    # Only a digest leaves the process. Do not publish any actual address or inode.
    return h(repr((locs, ids)).encode())


def prepare(stack):
    libc = ct.CDLL(None, use_errno=True)
    libc.mlock.argtypes = [ct.c_void_p, ct.c_size_t]
    libc.mlock.restype = ct.c_int
    files = []
    views = []
    for _ in range(2):
        fd = os.memfd_create("return-study", os.MFD_CLOEXEC)
        files.append(fd)
        stack.callback(os.close, fd)
        os.ftruncate(fd, LENGTH)
        for _ in range(2):
            v = stack.enter_context(mmap.mmap(fd, LENGTH, flags=mmap.MAP_SHARED))
            require(libc.mlock(address(v), LENGTH) == 0, "mlock unavailable")
            views.append(v)
    return files, views


def native(library):
    lib = ct.CDLL(str(library.resolve()))
    lib.draw_one.argtypes = []
    lib.draw_one.restype = ct.c_int
    lib.change.argtypes = [ct.c_void_p, ct.c_ubyte, ct.c_ubyte]
    lib.change.restype = ct.c_ubyte
    return lib


def capture(files, views, lib, library):
    first = now()
    info = identity(files, views)
    for offset in range(0, LENGTH, STRIDE):
        x = lib.draw_one()
        require(0 <= x < 8, "source failure")
        views[0][offset] = x
        views[2][offset] = x
    image = views[0][:]
    require(
        all(view[:] == image for view in views)
        and all(os.pread(fd, LENGTH, 0) == image for fd in files),
        "seed readback",
    )
    return {
        "allocated_utc": first,
        "read_utc": now(),
        "identities": info,
        "locked_bytes_per_view": LENGTH,
        "binary_sha256": h(library.read_bytes()),
        "source_sha256": h(Path(__file__).with_suffix(".c").read_bytes()),
        "image_sha256": h(image),
        "early": list(image[::STRIDE]),
    }


def settings(push, data):
    inputs = verify_sources(push, data)
    alias = "".join(
        f"{int(item['outputValue'][64:], 16):0256b}" for item in data["nist"]
    )
    require(len(alias) == N, "alias bit length")
    for earlier, later in pairwise(data["nist"]):
        require(
            sha512(bytes.fromhex(later["localRandomValue"])).hexdigest().upper()
            == earlier["precommitmentValue"],
            "NIST precommitment",
        )
    return [
        (shared, int(bit), z) for (shared, z), bit in zip(inputs, alias, strict=True)
    ]


def intervene(files, views, lib, choices):
    identity_before = identity(files, views)
    start = now()
    entries = []
    pointers = [address(v) for v in views]
    for i, (shared, alias, z) in enumerate(choices):
        offset = i * STRIDE
        x = views[0][offset]
        k = 2 * (1 - shared) + alias
        tic = time.perf_counter_ns()
        old = lib.change(pointers[k] + offset, x, z)
        ns = time.perf_counter_ns() - tic
        entries.append([x, shared, alias, z, old, *[v[offset] for v in views], ns])
    readback = [os.pread(fd, LENGTH, 0) for fd in files]
    return {
        "start_utc": start,
        "stop_utc": now(),
        "before": identity_before,
        "after": identity(files, views),
        "backing_digests": [h(a) for a in readback],
        "pread": [list(a[::STRIDE]) for a in readback],
        "rows": entries,
    }


def study(early, push, choices, late):
    from .alias_stats import analyze

    first, rd = clock(push)
    timestamp = datetime.fromisoformat
    require(
        timestamp(early["allocated_utc"])
        <= timestamp(early["read_utc"])
        <= timestamp(push["timestamp"])
        < first
        and release(rd + 2 * PULSES - 1)
        <= timestamp(late["start_utc"])
        <= timestamp(late["stop_utc"]),
        "clock order",
    )
    require(early["identities"] == late["before"] == late["after"], "changed mapping")
    require(
        early["source_sha256"] == h(Path(__file__).with_suffix(".c").read_bytes()),
        "native code version",
    )
    require(
        len(early["early"]) == len(choices) == len(late["rows"]) == N, "trial count"
    )
    initial = bytearray(LENGTH)
    initial[::STRIDE] = bytes(early["early"])
    require(h(initial) == early["image_sha256"], "initial image")
    after = [initial.copy(), initial.copy()]
    errors = []
    labels = []
    for i, (x, choice, row) in enumerate(
        zip(early["early"], choices, late["rows"], strict=True)
    ):
        shared, alias, z = choice
        y = x + (x & 6) + 1 + 2 * z
        after[1 - shared][i * STRIDE] = y
        left, right = (y, x) if shared else (x, y)
        if not (
            0 <= x < 8
            and row[:-1] == [x, shared, alias, z, x, left, left, right, right]
            and row[-1] > 0
        ):
            errors.append(i)
        labels.append((x, shared, alias, z))
    verified = [h(a) for a in after] == late["backing_digests"] and [
        list(a[::STRIDE]) for a in after
    ] == late["pread"]
    return {
        "passed": not errors and verified,
        "errors": errors,
        "backing_verified": verified,
        "start_challenge": first.isoformat(),
        "drand_round": rd,
        "lead_s": (first - timestamp(push["timestamp"])).total_seconds(),
        "held_s": (
            timestamp(late["start_utc"]) - timestamp(early["read_utc"])
        ).total_seconds(),
        **analyze(labels),
    }


def verify(folder, git=False):
    path = folder / "early.json"
    push = load(folder / "push.json")
    if git:
        ref = push["after"] + ":" + path.relative_to(ROOT).as_posix()
        require(
            subprocess.check_output(["git", "cat-file", "blob", ref], cwd=ROOT)
            == path.read_bytes(),
            "public record",
        )
    choices = settings(push, load(folder / "pulses.json"))
    result = study(load(path), push, choices, load(folder / "late.json"))
    require(result == load(folder / "analysis.json"), "analysis mismatch")
    return result


def acquire(folder, library):
    require(not folder.exists(), "fresh label only")
    folder.mkdir()
    with ExitStack() as stack:
        lib = native(library)
        files, views = prepare(stack)
        early = capture(files, views, lib, library)
        path = folder / "early.json"
        save(path, early)
        print(
            "Recorded",
            len(early["early"]),
            "bytes in two locked objects, four mappings.",
            h(path.read_bytes()),
            flush=True,
        )
        while True:
            value = input("First public push hash: ").strip()
            try:
                push = track(path, value)
                break
            except (
                requests.RequestException,
                ValueError,
                KeyError,
                subprocess.CalledProcessError,
            ) as error:
                print("Cannot verify push yet", type(error).__name__, flush=True)
        save(folder / "push.json", push)
        first, rd = clock(push)
        print(
            "Start",
            first,
            "Last",
            release(rd + 2 * PULSES - 1),
            "drand",
            rd,
            rd + 2 * PULSES - 1,
            flush=True,
        )
        while True:
            input("Press Enter when the registered releases have passed. ")
            try:
                data = download(push)
                choices = settings(push, data)
                break
            except (
                requests.RequestException,
                ValueError,
                KeyError,
                InvalidSignature,
            ) as error:
                print(
                    "Retry the same signed data only", type(error).__name__, flush=True
                )
        save(folder / "pulses.json", data)
        late = intervene(files, views, lib, choices)
        save(folder / "late.json", late)
        summary = study(early, push, choices, late)
        save(folder / "analysis.json", summary)
        print("All readback checks passed:", summary["passed"], flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("mode", choices=["verify", "acquire"])
    a.add_argument("--run", default="p28-first")
    a.add_argument("--library", type=Path)
    a.add_argument("--git", action="store_true")
    args = a.parse_args()
    require(
        args.run.startswith("p28-") and Path(args.run).name == args.run, "study label"
    )
    if args.mode == "verify":
        import json

        print(json.dumps(verify(BASE / args.run, args.git), indent=2))
    else:
        require(args.library is not None, "local compiled library needed")
        acquire(BASE / args.run, args.library)
