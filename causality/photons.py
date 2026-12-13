"""P25. Read, hash and reduce the Dryad optical quantum SWITCH probabilities."""

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / "data" / "p25"
VERSION = "https://datadryad.org/api/v2/versions/448155"
FILE = re.compile(r"Fig4_input_setting([01]{4})_vs_probability\.csv")
B2 = list(product((0, 1), repeat=2))
B4 = list(product((0, 1), repeat=4))


def bits(v):
    return "".join(str(x) for x in v)


def tables(index, archive):
    expected = {
        row["path"]: row["digest"]
        for row in index["_embedded"]["stash:files"]
        if FILE.fullmatch(row["path"]) and row["digestType"] == "sha-256"
    }
    if len(expected) != 16:
        raise ValueError("archive index")
    with zipfile.ZipFile(io.BytesIO(archive)) as group:
        if sorted(
            [name for name in group.namelist() if FILE.fullmatch(name)]
        ) != sorted(expected):
            raise ValueError("unexpected file set")
        body = io.StringIO()
        output = csv.writer(body, lineterminator="\n")
        output.writerow(["setting", "outcome", "probability", "stddev"])
        for filename, digest in sorted(expected.items()):
            setting = FILE.fullmatch(filename)[1]
            if group.getinfo(filename).file_size > 4096:
                raise ValueError("unexpected table size")
            raw = group.read(filename)
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError("file digest")
            entries = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
            if sorted(row[0] for row in entries) != [bits(e) for e in B4]:
                raise ValueError("outcomes")
            for x, p, sigma in sorted(entries):
                if not 0 <= F(p) <= 1 or not 0 <= F(sigma) <= 1:
                    raise ValueError("measurements")
                output.writerow((setting, x, p, sigma))
    return body.getvalue(), dict(sorted(expected.items()))


def download():
    import requests

    a = requests.get(VERSION + "/files", timeout=45)
    a.raise_for_status()
    b = requests.get(VERSION + "/download", timeout=45)
    b.raise_for_status()
    return tables(a.json(), b.content)


def read(folder=FOLDER):
    raw = (folder / "photons.csv").read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != json.loads((folder / "source.json").read_text())["combined_sha256"]
    ):
        raise ValueError("corrupt derived table")
    p = {}
    s = {}
    for row in csv.DictReader(io.StringIO(raw.decode("ascii"))):
        k = (tuple(map(int, row["setting"])), tuple(map(int, row["outcome"])))
        if k in p:
            raise ValueError("multiple outcomes")
        p[k], s[k] = F(row["probability"]), F(row["stddev"])
    if set(p) != set(product(B4, B4)):
        raise ValueError("incomplete")
    return p, s


def coefficients(setting, out):
    x1, x2, y, z = setting
    a1, a2, b, c = out
    t1 = F(int(y == 0 and b == 0 and a2 == x1), 8)
    t2 = F(int(y == 0 and b == 1 and a1 == x2), 8)
    t3 = F(int(x1 == x2 == 0 and b ^ c == y * z), 4)
    return {
        "term1": t1,
        "term2": t2,
        "term3": t3,
        "VBC": t1 + t2 + t3,
        "guess_1": F(int(a1 == x2), 16),
        "guess_2": F(int(a2 == x1), 16),
        "joint": F(int(a1 == x2 and a2 == x1), 16),
    }


def scores(p):
    return {
        k: float(sum(coefficients(i, o)[k] * v for (i, o), v in p.items()))
        for k in coefficients(B4[0], B4[0])
    }


def normalized(p):
    rows = {i: sum(p[i, o] for o in B4) for i in B4}
    return {(i, o): v / rows[i] for (i, o), v in p.items()}, rows


def reduce_pair(p, controls=None):
    external = [controls] if controls is not None else B2
    return [
        [
            sum(p[x + e, a + bc] for e in external for bc in B2) / len(external)
            for a in B2
        ]
        for x in B2
    ]


def perturbation(p, sigma, k, measure):
    # Each row is a separate unit simplex. For a linear statistic an exact
    # optimum fills the available mass in ascending or descending cost order.
    lo = F(0)
    hi = F(0)
    for i in B4:
        segments = []
        minimum = F(0)
        for o in B4:
            cost = coefficients(i, o)[measure]
            l = max(F(0), p[i, o] - k * sigma[i, o])
            u = min(F(1), p[i, o] + k * sigma[i, o])
            minimum += l
            segments.append((cost, u - l))
            lo += cost * l
            hi += cost * l
        if minimum > 1:
            raise ValueError("infeasible lower bound")
        for sense in (1, -1):
            remaining = 1 - minimum
            for cost, capacity in sorted(segments, reverse=sense < 0):
                mass = min(remaining, capacity)
                if sense == 1:
                    lo += cost * mass
                else:
                    hi += cost * mass
                remaining -= mass
            if remaining:
                raise ValueError("infeasible upper bound")
    return [float(lo), float(hi)]


def summary(p, sigma):
    q, rows = normalized(p)
    return {
        "row_sums": {bits(i): float(v) for i, v in rows.items()},
        "published_entries": scores(p),
        "normalized": scores(q),
        "error_boxes": {
            str(k): {name: perturbation(p, sigma, k, name) for name in ("joint", "VBC")}
            for k in (1, 2, 3)
        },
        "pair_marginal": [[float(v) for v in row] for row in reduce_pair(q)],
        "control_fixed": {
            bits(e): float(
                sum(
                    row[2 * x2 + x1] / 4
                    for (x1, x2), row in zip(B2, reduce_pair(q, e), strict=True)
                )
            )
            for e in B2
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    if parser.parse_args().download:
        csv_text, digests = download()
        if (FOLDER / "photons.csv").read_bytes() != csv_text.encode(
            "ascii"
        ) or digests != json.loads((FOLDER / "source.json").read_text())["digests"]:
            raise ValueError("source mismatch")
    print(json.dumps(summary(*read()), indent=2, allow_nan=False))
