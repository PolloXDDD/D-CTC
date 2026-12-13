"""Secondary, post-acquisition P22 sensitivity to specified intermittent models."""

import itertools
import json
from hashlib import sha512
from statistics import median

from scipy.stats import beta, binom

from .packet_recount import read


def bounds():
    late = read("late")["rows"]
    active = sum(r[1] for r in late)
    hits = sum(r[1] and r[0] == int(r[4], 16) for r in late)
    q = float(beta.ppf(0.99, hits + 1, active - hits))
    p = read("pulses")["nist"]
    pre = [
        sha512(bytes.fromhex(b["localRandomValue"])).hexdigest().upper()
        == a["precommitmentValue"]
        for a, b in itertools.pairwise(p)
    ]
    timings = [r[-1] for r in late]
    return {
        "n_active": active,
        "hits": hits,
        "q_upper": q,
        "p_at_limit": float(binom.cdf(hits, active, q)),
        "iid_trial_fraction_upper": (q - 0.25) / 0.75,
        "all_connected_match_by_minute": [
            sum(x[1] and x[0] != int(x[4], 16) for x in late[k : k + 256]) == 0
            for k in range(0, len(late), 256)
        ],
        "iid_whole_minute_fraction_upper_if_none": 1 - 0.01 ** (1 / 8),
        "adjacent_nist_precommitments": pre,
        "delivery_ns": [min(timings), median(timings), max(timings)],
    }


if __name__ == "__main__":
    print(json.dumps(bounds(), indent=2))
