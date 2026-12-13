"""Independent reduction of two published Delft Bell archives and remote-setting tests.

Without flags, use the published aggregate. --download reads authenticated-by-
digest source files in memory. No third-party scripts are executed or extracted.
"""

import argparse
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent / "data" / "p14-spins"
SOURCE = {
    "12703235": (
        "e8cf2991-3153-48ad-b67d-dfd7d7d97fd3/289c4850-6ed5-45a3-8b19-de8671f873a8",
        "c28eb0f075759aef620a0b2e00a70fd675ce712bc8214d11c103f5a3d29492c0",
        [("first", "bell_open_data.txt")],
    ),
    "12694403": (
        "86781ed5-3d14-4ac1-89a9-5e5cddecd748/3ef090cd-4426-48e7-8e77-44d545491667",
        "876967e1cbe402b775d25392b773386325499b2343b18bf401d1825f2008a176",
        [
            ("old", "bell_open_data_2_old_detector.txt"),
            ("new", "bell_open_data_2_new_detector.txt"),
        ],
    ),
}
START = {
    "first": (5426350, 5425700),
    "old": (5426000, 5425100),
    "new": (5425300, 5425100),
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def event(period, row):
    """Apply the source's herald, preparation and readout definitions once."""
    require(len(row) == 17, "wrong input columns")
    _, _, t, c, u, d, a, b, _, _, ra, rb, ea, eb, ma, mb = map(int, row[1:])
    same = int(c == d)
    if period == "first" and same:
        return None
    width = 52450 if period == "first" else 50000
    second = (4000, 2500)[d] if same else width
    if (
        not 0 <= t - START[period][c] < width
        or not 0 <= u - 250000 - START[period][d] < second
    ):
        return None
    if ea or eb or 0 < ma <= 250 or 0 < mb <= 250:
        return None
    require(a in (0, 1) and b in (0, 1), "missing setting")
    x, y = (int(10620 < r <= 14320) for r in (ra, rb))
    return same, a, b, x, y


def reduce(directory=None):
    aggregates = {}
    for id_, (path, digest, files) in SOURCE.items():
        if directory is None:
            with urlopen("https://data.4tu.nl/file/" + path, timeout=35) as source:
                archive = source.read(1000000)
        else:
            archive = (directory / (id_ + ".zip")).read_bytes()
        require(sha256(archive).hexdigest() == digest, "unexpected 4TU release")
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            for period, filename in files:
                rows = list(csv.reader(io.StringIO(z.read(filename).decode("ascii"))))
                tally = Counter()
                for row in rows:
                    trial = event(period, row)
                    if trial is not None:
                        tally[trial] += 1
                aggregates[period] = {
                    "archived_candidates": len(rows),
                    "columns": ["same_detector", "a", "b", "x", "y", "count"],
                    "valid_counts": [[*k, tally[k]] for k in sorted(tally)],
                }
    return aggregates


def trials(aggregate, periods):
    events = []
    for period in periods:
        for same, a, b, x, y, n in aggregate[period]["valid_counts"]:
            events.extend([(period, same, a, b, x ^ (a & same), y)] * n)
    return events


def validate(events, expected, wins):
    setting_counts = [
        sum((e[2], e[3]) == setting for e in events)
        for setting in product(range(2), repeat=2)
    ]
    won = sum((x ^ y) == (a & b) for _, _, a, b, x, y in events)
    require(setting_counts == expected, "Delft setting totals differ")
    require(won == wins, "game score differs")
    return {"n": len(events), "counts": setting_counts, "wins": won}


def local(events, receiver):
    for period, h, a, b, x, y in events:
        l, r, z = (a, b, x) if receiver == "A" else (b, a, y)
        yield period, h, l, r, z


def table(events, receiver):
    grouped = defaultdict(list)
    for _, _, l, r, z in local(events, receiver):
        grouped[l, r].append(z)
    return [[l, r, sum(v), len(v)] for (l, r), v in sorted(grouped.items())]


def overlap(n, g, b):
    """Unnormalized exact masses for matched zeros plus matched ones."""
    count = Counter()
    for k in range(max(0, b + g - n), min(g, b) + 1):
        count[n - g - b + 2 * k] += comb(g, k) * comb(n - g, b - k)
    require(count.total() == comb(n, b), "overlap mass error")
    return count


def decode(train, test, receiver):
    training = table(train, receiver)
    freq = {(l, r): Fraction(z, n) for l, r, z, n in training}
    flip = [int(freq[l, 1] < freq[l, 0]) for l in (0, 1)]
    correct_train = sum((z ^ flip[l]) == r for _, _, l, r, z in local(train, receiver))
    strata = defaultdict(list)
    for period, h, l, r, z in local(test, receiver):
        strata[period, h, l].append((r, z ^ flip[l]))
    data = []
    mass = Counter({0: 1})
    observed = 0
    expected = Fraction(0)
    for group, pairs in sorted(strata.items()):
        n = len(pairs)
        remote = sum(r for r, g in pairs)
        ones = sum(g for r, g in pairs)
        good = sum(r == g for r, g in pairs)
        expected += Fraction(ones * remote + (n - ones) * (n - remote), n)
        observed += good
        data.append([*group, n, remote, ones, good])
        part = overlap(n, ones, remote)
        acc = Counter()
        for i, c in mass.items():
            for j, f in part.items():
                acc[i + j] += c * f
        mass = acc
    require(
        sum(i * c for i, c in mass.items()) == expected * mass.total(),
        "conditional mean error",
    )
    tail = sum(c for i, c in mass.items() if i >= observed) / mass.total()
    return {
        "flip_by_setting": flip,
        "training_correct": correct_train,
        "test_correct": observed,
        "test_null_mean": float(expected),
        "one_sided_p": tail,
        "flag": tail < 0.005,
        "frequency_columns": ["local", "remote", "aligned_ones", "total"],
        "train_table": training,
        "test_table": table(test, receiver),
        "stratum_columns": [
            "period",
            "same_detector",
            "local",
            "n",
            "remote_ones",
            "guessed_ones",
            "correct",
        ],
        "strata": data,
    }


def analyze(aggregate):
    train = trials(aggregate, ["first"])
    test = trials(aggregate, ["old", "new"])
    return {
        "run1": validate(train, [53, 79, 62, 51], 196),
        "run2": validate(test, [69, 69, 78, 84], 237),
        "A_to_B": decode(train, test, "B"),
        "B_to_A": decode(train, test, "A"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--archives",
        type=Path,
        help="local directory containing 12703235.zip and 12694403.zip",
    )
    mode.add_argument(
        "--download", action="store_true", help="fetch the original 4TU data"
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="write new aggregate and analysis without replacing originals",
    )
    args = parser.parse_args()
    path = ROOT / "aggregate.json"
    agg = (
        reduce(args.archives)
        if args.archives or args.download
        else json.loads(path.read_text())
    )
    result = analyze(agg)
    if args.save:
        ROOT.mkdir(parents=True, exist_ok=True)
        for out, obj in [(path, agg), (ROOT / "analysis.json", result)]:
            with out.open("x") as file:
                file.write(json.dumps(obj, indent=2) + "\n")
    else:
        require(agg == json.loads(path.read_text()), "aggregate mismatch")
        require(
            result == json.loads((ROOT / "analysis.json").read_text()),
            "reduction mismatch",
        )
    print(json.dumps(result, indent=2))
