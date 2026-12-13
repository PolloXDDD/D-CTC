"""Analyze the precommitted split-job write challenge and its physical controls."""

import json
from collections import defaultdict
from datetime import datetime
from math import sqrt

from .beacon import OUT, ROOT, read_challenge, release
from .designs import TEMPORAL_BITS
from .evidence import read_run, require


def sign_tail(weights, observed):
    """Integer coefficients of the Laurent polynomial of independent signs."""
    masses = {0: 1}
    for w in weights:
        nxt = defaultdict(int)
        for total, count in masses.items():
            nxt[total + w] += count
            nxt[total - w] += count
        masses = nxt
    require(sum(masses.values()) == 1 << len(weights), "lost assignment")
    return sum(count for total, count in masses.items() if abs(total) >= abs(observed))


def weights_for(pubs, labels):
    slots = sorted(pubs, key=lambda entry: entry[0]["slot"])
    require(
        [r["slot"] for r, b in slots] == list(range(32)), "incomplete temporal record"
    )
    return [2 * int(bits[c].sum()) - len(bits[c]) for _, bits in slots for c in labels]


def dot(x, y):
    return sum(i * j for i, j in zip(x, y, strict=True))


def temporal_analysis():
    raw = read_challenge()
    challenge = json.loads(OUT.read_text())
    early, late = [ROOT / "results" / name for name in ("p06-early", "p06-late")]
    t0, t1 = [
        datetime.fromisoformat(
            json.loads((folder / "receipt.json").read_text())["created"]
        )
        for folder in (early, late)
    ]
    committed = datetime.fromisoformat(challenge["github_push"]["timestamp"])
    scheduled = release(challenge["beacon"]["round"])
    require(t0 < committed < scheduled < t1, "invalid order")
    w = weights_for(read_run(early), TEMPORAL_BITS)
    z = [2 * ((word >> (7 - i)) & 1) - 1 for word in raw for i in range(8)]
    other = z[8:] + z[:8]
    late_pubs = read_run(late)
    late_w = weights_for(late_pubs, TEMPORAL_BITS)
    old = weights_for(late_pubs, TEMPORAL_BITS.lower())
    n = 64 * len(w)
    observed = dot(w, z)
    tail = sign_tail(w, observed)
    total = 1 << len(w)
    return {
        "randomized_addresses": len(w),
        "early_bits": n,
        "early_matches": (n + observed) // 2,
        "signed_alignment": observed / n,
        "max_abs_alignment_given_early": sum(map(abs, w)) / n,
        "conditional_null_sd": sqrt(dot(w, w)) / n,
        "tail_assignments": str(tail),
        "all_assignments": str(total),
        "exact_two_sided_p": tail / total,
        "screen_flag": tail / total < 0.01 or abs(observed / n) > 0.05,
        "early_shifted_alignment": dot(w, other) / n,
        "late_write_accuracy": (1 + dot(late_w, z) / n) / 2,
        "late_shifted_alignment": dot(late_w, other) / n,
        "old_zero_rate": (1 - sum(old) / n) / 2,
        "controls_pass": (1 + dot(late_w, z) / n) / 2 > 0.9,
        "committed_to_scheduled_seconds": (scheduled - committed).total_seconds(),
        "scheduled_to_late_submission_seconds": (t1 - scheduled).total_seconds(),
    }


if __name__ == "__main__":
    print(json.dumps(temporal_analysis(), indent=2))
