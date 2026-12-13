"""Alternative P24 recount using only Python's standard library and measured bytes."""

from csv import reader
from gzip import open as open_gzip
from json import dumps, loads
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "data"


def fair_tail(successes, n):
    # Sum the upper tail near the middle using exact integers in the central strip.
    k = (n + 1) // 2
    scale = 1 << n
    at = comb(n, k)
    numerator = (scale + (at if n % 2 == 0 else 0)) // 2
    while k > successes:
        at = at * k // (n - k + 1)
        k -= 1
        numerator += at
    while k < successes:
        numerator -= at
        at = at * (n - k) // (k + 1)
        k += 1
    return numerator / scale


def check(directory):
    # Use the actual sum result. Membership is equivalent to return in two steps
    # because the map has just one pair of period two and no fixed byte.
    total, different = 0, 0
    grouped = [0, 0]
    counts = [0, 0]
    last = 0
    paired = shifted = 0
    bits = [0] * 8
    with open_gzip(directory / "records.csv.gz", "rt", encoding="ascii") as f:
        for row in reader(f):
            if row[0] == "row":
                continue
            i, _, s, x, c, a, old, o, b, n1, n2, d1, d2, error = map(int, row)
            if (
                i != total
                or s != x
                or x != c
                or x != old
                or min(n1, n2, d1, d2) <= 0
                or error
            ):
                raise ValueError("invalid hardware record")
            path, label = divmod(a, 128)
            actual, other = (o, b) if path else (b, o)
            if other != x or actual != (old + 2 * (old // 2) + 1 + 2 * label) % 256:
                raise ValueError("update error")
            membership = (actual + 2 * (actual // 2) + 1 + 2 * label - x) % 256 == 0
            grouped[path] += membership
            counts[path] += 1
            different += int((x >= 128) != bool(path))
            if i % 2:
                paired += int((last >= 128) == bool(path))
                for j in range(8):
                    bits[j] += int((last ^ a) & (1 << j) == 0)
            elif i:
                shifted += int((last >= 128) == bool(path))
            last = a
            total += 1
    ref = loads((directory / "analysis.json").read_text())
    if counts != [ref["routes"][k]["hit"]["n"] for k in ("spare", "original")]:
        raise ValueError("route count mismatch")
    if grouped != [ref["routes"][k]["hit"]["count"] for k in ("spare", "original")]:
        raise ValueError("support count mismatch")
    if (
        different != ref["primary"]["early_high_differs_from_route"]["count"]
        or total != ref["N"]
    ):
        raise ValueError("second count mismatch")
    tails = [fair_tail(grouped[1], sum(grouped)), fair_tail(different, total)]
    for name, var in zip(
        ["route_given_hit", "early_high_differs_from_route"], tails, strict=True
    ):
        if abs(var - ref["primary"][name]["upper_p"]) > 1e-10:
            raise ValueError("tail mismatch")
    return {
        "rows": total,
        "trials_spare_original": counts,
        "period_2_spare_original": grouped,
        "different": different,
        "upper_tails": tails,
        "equal_route_first_pair_at_row_zero": paired,
        "equal_route_first_pair_at_row_one": shifted,
        "same_bit_lsb_to_msb": bits,
    }


if __name__ == "__main__":
    print(dumps(check(ROOT / "p24"), indent=2))
