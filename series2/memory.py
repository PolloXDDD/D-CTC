"""A live, delayed-choice test and offline verifier for the P12 classical boundary."""

import argparse
import json
import mmap
import re
import subprocess
import time
from datetime import UTC, datetime
from hashlib import sha256
from math import sqrt

import requests
from py_ecc.bls import G2Basic

from dctc.beacon import ACTIVITY, CHAIN, PUBLIC_KEY, ROOT, release, require, round_after

PULSES = 32
N = 128 * PULSES
DATA = ROOT / "series2" / "data"


def now():
    return datetime.now(UTC).isoformat()


def save(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write("\n")


def load(path):
    return json.loads(path.read_bytes())


def bits(mapping):
    return "".join(map(str, mapping[:]))


def timed_reads(mapping, i):
    t = time.perf_counter_ns()
    for _ in range(32):
        mapping[i]
    return time.perf_counter_ns() - t


def track(file, oid):
    require(re.fullmatch("[0-9a-f]{40}", oid), "use full commit")
    obj = f"{oid}:{file.relative_to(ROOT).as_posix()}"
    require(
        subprocess.check_output(["git", "cat-file", "blob", obj], cwd=ROOT)
        == file.read_bytes(),
        "early file changed",
    )
    r = requests.get(
        ACTIVITY, params={"activity_type": "push", "per_page": 100}, timeout=20
    )
    r.raise_for_status()
    (candidate,) = [
        e for e in r.json() if e["after"] == oid and e["ref"] == "refs/heads/main"
    ]
    return {key: candidate[key] for key in ("after", "id", "timestamp", "ref")}


def unpack(pulses, push):
    n = round_after(push["timestamp"])
    require(len(pulses) == PULSES, "incomplete challenge")
    previous = None
    digits = ""
    for j, p in enumerate(pulses):
        require(p["round"] == n + j, "wrong pulse")
        sig = bytes.fromhex(p["signature"])
        prev = bytes.fromhex(p["previous_signature"])
        require(previous in (None, prev), "inconsistent signature chain")
        message = sha256(prev + (n + j).to_bytes(8, "big")).digest()
        require(G2Basic.Verify(PUBLIC_KEY, message, sig), "invalid BLS signature")
        require(sha256(sig).hexdigest() == p["randomness"], "wrong randomness")
        digits += f"{int(p['randomness'], 16):0256b}"
        previous = sig
    return [(int(digits[2 * i]), int(digits[2 * i + 1])) for i in range(N)]


def read_pulses(n):
    with requests.Session() as http:
        for i in range(n, n + PULSES):
            resp = http.get(f"https://api.drand.sh/{CHAIN}/public/{i}", timeout=20)
            resp.raise_for_status()
            item = resp.json()
            yield {
                k: item[k]
                for k in ("round", "signature", "previous_signature", "randomness")
            }


def acquire(folder):
    folder.mkdir(parents=True)
    path = folder / "early.json"
    started = time.monotonic_ns()
    with mmap.mmap(-1, 2 * N) as mapping:
        start = now()
        delays = []
        for i in range(2 * N):
            a = timed_reads(mapping, i)
            b = timed_reads(mapping, i)
            mapping[i] = int(b > a)
            delays.append([a, b])
        original = bits(mapping)
        save(
            path,
            {
                "start_utc": start,
                "read_utc": now(),
                "bits": original,
                "read_pairs_ns": delays,
            },
        )
        digest = sha256(path.read_bytes()).hexdigest()
        print("Committed input file ready", digest, flush=True)
        while True:
            oid = input(
                "Enter the first public commit containing the early record: "
            ).strip()
            try:
                push = track(path, oid)
                break
            except (
                requests.RequestException,
                ValueError,
                subprocess.CalledProcessError,
            ) as exc:
                print(
                    "Keep this mapping open. Retry publication check",
                    type(exc).__name__,
                    flush=True,
                )
        save(folder / "push.json", push)
        n = round_after(push["timestamp"])
        end = release(n + PULSES - 1)
        print(
            "Designated first and last rounds",
            n,
            n + PULSES - 1,
            release(n),
            end,
            flush=True,
        )
        while True:
            input(
                "Press Enter after the last scheduled release to verify all pulses and write. "
            )
            if datetime.now(UTC) < end:
                print("Not released yet.", flush=True)
                continue
            try:
                pulses = list(read_pulses(n))
            except (requests.RequestException, KeyError, ValueError) as exc:
                print(
                    "Keep mapping open. Retry identical pulse numbers",
                    type(exc).__name__,
                    flush=True,
                )
                continue
            break
        save(folder / "pulses.json", pulses)
        choices = unpack(pulses, push)
        require(sha256(path.read_bytes()).hexdigest() == digest, "early file changed")
        before = bits(mapping)
        stamp = now()
        for i, (r, b) in enumerate(choices):
            mapping[2 * i + r] = b
        after = bits(mapping)
        save(
            folder / "late.json",
            {
                "early_sha256": digest,
                "chain": CHAIN,
                "before": before,
                "after": after,
                "first_release": release(n).isoformat(),
                "last_release": end.isoformat(),
                "write_start": stamp,
                "read_end": now(),
                "elapsed_ns": time.monotonic_ns() - started,
            },
        )
    save(folder / "analysis.json", analyze(folder, choices))
    print("All trial records saved", flush=True)


def exact_tail(m, s):
    """Two-sided fair-sign tail with exact integers before final division."""
    require(abs(s) <= m and (s - m) % 2 == 0, "invalid sign sum")
    w = 1
    acc = 0
    for k in range(m + 1):
        if abs(2 * k - m) >= abs(s):
            acc += w
        w = w * (m - k) // (k + 1)
    return acc / (1 << m)


def analyze(folder, verified=None):
    early = load(folder / "early.json")
    late = load(folder / "late.json")
    push = load(folder / "push.json")
    pulses = load(folder / "pulses.json")
    choices = unpack(pulses, push) if verified is None else verified
    require(
        late["early_sha256"]
        == sha256((folder / "early.json").read_bytes()).hexdigest(),
        "early file mismatch",
    )
    require(late["chain"] == CHAIN, "wrong beacon")
    start = release(round_after(push["timestamp"]))
    stop = release(round_after(push["timestamp"]) + PULSES - 1)
    require(
        late["first_release"] == start.isoformat()
        and late["last_release"] == stop.isoformat(),
        "release mismatch",
    )
    epoch = [
        datetime.fromisoformat(t)
        for t in (
            early["start_utc"],
            early["read_utc"],
            push["timestamp"],
            late["first_release"],
            late["last_release"],
            late["write_start"],
            late["read_end"],
        )
    ]
    x = early["bits"]
    require(
        x == "".join(str(int(b > a)) for a, b in early["read_pairs_ns"]),
        "timer decoding mismatch",
    )
    require(
        all(
            len(t) == 2 * N and set(t) <= {"0", "1"}
            for t in (x, late["before"], late["after"])
        ),
        "bad bit record",
    )
    active = idle = writes = stable = m = 0
    scores = [0] * PULSES
    for i, (r, b) in enumerate(choices):
        a, u = 2 * i + r, 2 * i + 1 - r
        active += int(x[a]) == b
        idle += int(x[u]) == b
        writes += int(late["after"][a]) == b
        stable += late["after"][u] == x[u]
        m += x[a] != x[u]
        scores[i // 128] += (2 * b - 1) * (int(x[a]) - int(x[u]))
    s = active - idle
    require(s == sum(scores), "score mismatch")
    p = exact_tail(m, s)
    selected_p = exact_tail(N, 2 * active - N)
    return {
        "pairs": N,
        "unequal_pairs": m,
        "prewrite_retention": late["before"] == x,
        "writes_correct": writes,
        "untouched_stable": stable,
        "early_selected_matches": active,
        "early_untouched_matches": idle,
        "D": s / N,
        "D_null_sd": sqrt(m) / N,
        "D_exact_p": p,
        "selected_exact_p": selected_p,
        "per_round_sign_sums": scores,
        "release_gap_seconds": (start - epoch[2]).total_seconds(),
        "controls_pass": epoch == sorted(set(epoch))
        and late["before"] == x
        and writes == stable == N,
        "flag": min(p, selected_p) < 0.005 or abs(s / N) > 0.05,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["acquire", "verify"])
    parser.add_argument("run", nargs="?", default="p12-first")
    args = parser.parse_args()
    require(re.fullmatch("p12-[a-z0-9-]+", args.run), "invalid label")
    dest = DATA / args.run
    if args.action == "acquire":
        acquire(dest)
    else:
        observed = analyze(dest)
        require(observed == load(dest / "analysis.json"), "replay mismatch")
        print(json.dumps(observed, indent=2))
