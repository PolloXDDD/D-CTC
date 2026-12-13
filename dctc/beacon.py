"""Bind a publicly pushed record to an as-yet-unreleased drand mainnet round."""

import argparse
import json
import re
import subprocess
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import requests
from py_ecc.bls import G2Basic

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "p06-challenge.json"
RAW = "results/p06-early/shots.jsonl"
CHAIN = "8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce"
PUBLIC_KEY = bytes.fromhex(
    "868f005eb8e6e4ca0a47c8a77ceaa5309a47978a7c71bc5cce96366b5d7a569937c529eeda66c7293784a9402801af31"
)
GENESIS = 1595431050
PERIOD = 30
GAP = 90
ACTIVITY = "https://api.github.com/repos/PolloXDDD/D-CTC/activity"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def round_after(timestamp):
    """First round whose nominal release is >= 90 s after the push."""
    seconds = int(datetime.fromisoformat(timestamp).timestamp()) + GAP - GENESIS
    return 1 + (seconds + PERIOD - 1) // PERIOD


def release(n):
    return datetime.fromtimestamp(GENESIS + PERIOD * (n - 1), tz=UTC)


def verify(record, raw_path=ROOT / RAW):
    pulse = record["beacon"]
    require(record["chain"] == CHAIN, "wrong chain")
    require(
        record["early_sha256"] == sha256(raw_path.read_bytes()).hexdigest(),
        "early data changed",
    )
    n = round_after(record["github_push"]["timestamp"])
    require(pulse["round"] == n, "wrong round")
    sig = bytes.fromhex(pulse["signature"])
    prev = bytes.fromhex(pulse["previous_signature"])
    require(len(sig) == len(prev) == 96, "BLS signature length")
    message = sha256(prev + n.to_bytes(8, "big")).digest()
    require(G2Basic.Verify(PUBLIC_KEY, message, sig), "invalid BLS signature")
    randomness = sha256(sig).digest()
    require(randomness.hex() == pulse["randomness"], "bad signature digest")
    return randomness


def read_challenge():
    return verify(json.loads(OUT.read_text()))


def request_json(url, **kwargs):
    r = requests.get(url, timeout=20, **kwargs)
    r.raise_for_status()
    return r.json()


def identify(commit):
    require(re.fullmatch("[0-9a-f]{40}", commit), "use a full SHA")
    committed = subprocess.check_output(["git", "show", f"{commit}:{RAW}"], cwd=ROOT)
    require(committed == (ROOT / RAW).read_bytes(), "commit differs from local shots")
    activity = request_json(ACTIVITY, params={"activity_type": "push", "per_page": 100})
    matches = [
        event
        for event in activity
        if event["after"] == commit and event["ref"] == "refs/heads/main"
    ]
    require(len(matches) == 1, "unique public push not yet visible")
    return {k: matches[0][k] for k in ("id", "after", "timestamp", "ref")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "commit", help="full hash of the first push of the raw early shots"
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="after release, verify and save the designated pulse",
    )
    args = parser.parse_args()
    push = identify(args.commit)
    n = round_after(push["timestamp"])
    print("push", push, "round", n, "target", release(n).isoformat(), flush=True)
    if not args.save:
        return
    require(datetime.now(UTC) >= release(n), "round not released yet")
    pulse = request_json(f"https://api.drand.sh/{CHAIN}/public/{n}")
    record = {
        "github_push": push,
        "early_sha256": sha256((ROOT / RAW).read_bytes()).hexdigest(),
        "chain": CHAIN,
        "beacon": {
            k: pulse[k]
            for k in ("round", "previous_signature", "signature", "randomness")
        },
    }
    verify(record)
    with OUT.open("x") as f:
        f.write(json.dumps(record, indent=2) + "\n")
    print("BLS signature verified and challenge saved")


if __name__ == "__main__":
    main()
