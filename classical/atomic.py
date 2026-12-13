"""Replay every row of P24. The native acquisition and the analysis are separate."""

import argparse
import gzip
import hashlib
import io
import json
import subprocess
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.stats import beta, binomtest, chisquare

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "classical" / "data" / "p24"
N = 262144


def verify_files(folder=FOLDER, git=False):
    meta = json.loads((folder / "acquisition.json").read_text())
    source = "classical/atomic.c"
    payload = (folder / "records.csv.gz").read_bytes()
    if hashlib.sha256(payload).hexdigest() != meta["gzip_sha256"]:
        raise ValueError("changed gzip")
    raw = gzip.decompress(payload)
    if hashlib.sha256(raw).hexdigest() != meta["record_sha256"]:
        raise ValueError("changed CSV")
    push = meta["protocol_push"]
    if (
        hashlib.sha256((ROOT / source).read_bytes()).hexdigest()
        != meta["source_sha256"]
    ):
        raise ValueError("changed C source")
    if git:
        components = [source, "classical/protocols/24-atomic.md"]
        if folder.name in ("p24a", "p24b"):
            components.append("classical/protocols/24r-repeat.md")
        for name in components:
            blob = subprocess.check_output(
                ["git", "show", f"{push['after']}:{name}"], cwd=ROOT
            )
            if blob != (ROOT / name).read_bytes():
                raise ValueError("protocol revision")
    t0 = Decimal(meta["start_unix_s"])
    t1 = Decimal(meta["stop_unix_s"])
    if (
        not Decimal(int(datetime.fromisoformat(push["timestamp"]).timestamp()))
        < t0
        < t1
    ):
        raise ValueError("inconsistent local timing")
    if meta["early_termination"]:
        raise ValueError("incomplete run")
    return raw


def exact(k, n, p):
    k, n = int(k), int(n)
    outcome = binomtest(k, n, p)
    ci = outcome.proportion_ci(0.99)
    return {
        "count": k,
        "n": n,
        "rate": k / n,
        "reference": p,
        "upper_p": float(binomtest(k, n, p, alternative="greater").pvalue),
        "two_sided_p": float(outcome.pvalue),
        "cp99": [float(ci.low), float(ci.high)],
    }


def extrema(values):
    return {
        "min": int(values.min()),
        "median": float(np.median(values)),
        "max": int(values.max()),
    }


def analyze(data):
    a = np.loadtxt(io.BytesIO(data), delimiter=",", skiprows=1, dtype=np.int64)
    if a.shape != (N, 14) or not np.array_equal(a[:, 0], np.arange(N)):
        raise ValueError("row identities or length")
    _, side, seed, x, copy, u, old, orig, spare, first, second, t1, t2, flag = a.T
    if np.any((side < 0) | (side > 1)) or np.any((a[:, 2:9] < 0) | (a[:, 2:9] > 255)):
        raise ValueError("field range")
    z = u & 127
    r = (u >> 7).astype(bool)
    h = x >> 7
    chosen = np.where(r, orig, spare)
    unchosen = np.where(r, spare, orig)
    expected = (2 * x + 1 - (x & 1) + 2 * z) & 255
    hit = x == ((170 - 85 * (x & 1) - 2 * z) & 255)
    output_hit = chosen == ((170 - 85 * (chosen & 1) - 2 * z) & 255)
    errors = {
        "early": np.count_nonzero(x != seed),
        "copy": np.count_nonzero(copy != seed),
        "previous": np.count_nonzero(old != x),
        "chosen": np.count_nonzero(chosen != expected),
        "unchosen": np.count_nonzero(unchosen != x),
        "parity": np.count_nonzero((chosen & 1) == (x & 1)),
        "timing": np.count_nonzero((flag != 0) | (t1 <= 0) | (t2 <= 0)),
        "instructions": np.count_nonzero(
            (first < 1) | (second < 1) | (first > 1048576) | (second > 1048576)
        ),
    }
    primary = {
        "route_given_hit": exact((hit & r).sum(), hit.sum(), 0.5),
        "early_high_differs_from_route": exact((h != r).sum(), N, 0.5),
    }
    rows = {}
    for name, mask in [("original", r), ("spare", ~r)]:
        n = mask.sum()
        k = hit[mask].sum()
        rows[name] = {
            "hit": exact(k, n, 1 / 128),
            "early_high": exact(h[mask].sum(), n, 0.75),
            "late_hit": exact(output_hit[mask].sum(), n, 1 / 64),
            "late_high": exact((chosen[mask] >> 7).sum(), n, 0.5),
            "changed_parity": int(
                np.count_nonzero((chosen[mask] & 1) != (x[mask] & 1))
            ),
            "update_ticks": extrema(t2[mask]),
        }

    def subset(mask):
        return [
            int(v)
            for v in [
                mask.sum(),
                (mask & r).sum(),
                (mask & r & hit).sum(),
                (mask & ~r & hit).sum(),
                (mask & (h != r)).sum(),
            ]
        ]

    table = np.bincount(u, minlength=256)
    labels = z[::2] == z[1::2]
    routes = r[::2] == r[1::2]
    remaining = beta.ppf(
        0.99,
        rows["original"]["hit"]["count"] + 1,
        rows["original"]["hit"]["n"] - rows["original"]["hit"]["count"],
    )
    high_upper = beta.ppf(
        0.99,
        primary["early_high_differs_from_route"]["count"] + 1,
        N - primary["early_high_differs_from_route"]["count"],
    )
    return {
        "N": N,
        "errors": {k: int(v) for k, v in errors.items()},
        "primary": primary,
        "routes": rows,
        "iid_mixture_limit_99_posthoc": {
            "per_setting": float(max(0, (128 * remaining - 1) / 127)),
            "averaged": float(max(0, 8 * (high_upper - 0.5))),
        },
        "subset_columns": [
            "trials",
            "original_trials",
            "original_hits",
            "spare_hits",
            "different_high_route",
        ],
        "address_roles": [subset(side == v) for v in (0, 1)],
        "block_size": 2048,
        "blocks": [subset((a[:, 0] // 2048) == m) for m in range(128)],
        "timing": {"choice_ticks": extrema(t1), "update_ticks": extrema(t2)},
        "source_checks": {
            "first_draw_tries": extrema(first),
            "second_draw_tries": extrema(second),
            "retries": int(first.sum() + second.sum() - 2 * N),
            "late_byte_histogram": table.tolist(),
            "pearson_chi2": float(chisquare(table).statistic),
            "pearson_p": float(chisquare(table).pvalue),
            "same_route_disjoint_neighbors": exact(routes.sum(), N // 2, 0.5),
            "same_label_disjoint_neighbors": exact(labels.sum(), N // 2, 1 / 128),
            "same_route_runs_transitions": int((r[1:] != r[:-1]).sum()),
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--git", action="store_true")
    args = p.parse_args()
    print(json.dumps(analyze(verify_files(git=args.git)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
