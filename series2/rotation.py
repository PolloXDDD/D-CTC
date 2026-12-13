"""Archived optical measurements and a separate analytic rotating-ring calculation."""

import argparse
import csv
import io
import itertools
import json
import math
import statistics
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

STORE = Path(__file__).resolve().parent / "data" / "p15-rotation"
RING = "https://ndownloader.figshare.com/files/41562111"
RING_SHA = "641e01751120128a185e2ab685024ec0658399cca5cc8c008d25c36e2d80f79e"
EOP = (
    "https://maia.usno.navy.mil/ser7/finals2000A.all",
    "https://datacenter.iers.org/data/9/finals2000A.all",
)
RADIUS = 6378136.6
C = 299792458
OMEGA = 7.2921151467064e-5


def obtain():
    with urlopen(RING, timeout=35) as response:
        ring = response.read()
    if sha256(ring).hexdigest() != RING_SHA:
        raise ValueError("expected the original measurement and model file")
    epoch = [
        float(v[0])
        for v in list(csv.reader(io.StringIO(ring.decode()), delimiter="\t"))[1:]
    ]
    start = math.floor(min(epoch))
    end = math.ceil(max(epoch))
    copies = []
    for link in EOP:
        with urlopen(link, timeout=35) as resp:
            lines = resp.read().decode("ascii").splitlines()
        selected = [
            (int(float(t[7:15])), t[79:86].strip(), t[86:93].strip())
            for t in lines
            if t[57] == "I" and start <= float(t[7:15]) <= end
        ]
        if [v[0] for v in selected] != list(range(start, end + 1)):
            raise ValueError("missing Earth observation")
        copies.append(selected)
    if copies[0] != copies[1]:
        raise ValueError("EOP sources differ")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["mjd", "lod_ms", "formal_error_ms"])
    writer.writerows(copies[0])
    return ring, out.getvalue()


def travel(lod_ms):
    omega = OMEGA / (1 + lod_ms / 86400000)
    v = omega * RADIUS
    if not abs(v) < C:
        raise ValueError("superluminal material station")
    return {
        "beta": v / C,
        "longer_seconds": 2 * math.pi * RADIUS / (C - v),
        "shorter_seconds": 2 * math.pi * RADIUS / (C + v),
        "difference_ns": 1e9 * 4 * math.pi * omega * RADIUS**2 / (C * C - v * v),
    }


def analyze(raw, eop):
    if sha256(raw).hexdigest() != RING_SHA:
        raise ValueError("ring data changed")
    rows = list(csv.reader(io.StringIO(raw.decode()), delimiter="\t"))
    data = [tuple(map(float, r)) for r in rows[1:]]
    if len(data) != 1064 or not all(t[0] < v[0] for t, v in itertools.pairwise(data)):
        raise ValueError("bad observation coverage")
    e = [x for _, x, _ in data]
    m = [y for _, _, y in data]
    residual = [(x - y) * 1e6 for x, y in zip(e, m, strict=True)]
    lod = [float(line["lod_ms"]) for line in csv.DictReader(io.StringIO(eop))]
    speed = [travel(t) for t in lod]
    return {
        "ring_measurement": {
            "observations": len(e),
            "mjd": [data[0][0], data[-1][0]],
            "observed_hz_range": [460.868544 + min(e), 460.868544 + max(e)],
            "observed_hz_mean": 460.868544 + statistics.mean(e),
            "observation_model_r": statistics.correlation(e, m),
            "residual_mean_microhz": statistics.mean(residual),
            "residual_rms_microhz": math.sqrt(statistics.mean(x * x for x in residual)),
            "max_abs_residual_microhz": max(map(abs, residual)),
        },
        "earth_rate": {"days": len(lod), "range_lod_ms": [min(lod), max(lod)]},
        "analytic_equatorial_estimate": {
            k: [min(v[k] for v in speed), max(v[k] for v in speed)] for k in speed[0]
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="compare archived data to two online IERS sources and Figshare",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="create the archived reduction without replacing existing files",
    )
    opts = parser.parse_args()
    ring_path = STORE / "Measurement_Model.txt"
    eop_path = STORE / "earth.csv"
    if opts.refresh or opts.save:
        ring, eop = obtain()
    else:
        ring, eop = ring_path.read_bytes(), eop_path.read_text()
    result = analyze(ring, eop)
    if opts.save:
        STORE.mkdir(parents=True, exist_ok=True)
        with ring_path.open("xb") as f:
            f.write(ring)
        with eop_path.open("x") as f:
            f.write(eop)
        with (STORE / "analysis.json").open("x") as f:
            f.write(json.dumps(result, indent=2) + "\n")
    elif opts.refresh and (
        ring != ring_path.read_bytes() or eop != eop_path.read_text()
    ):
        raise ValueError("new data release differs from the archive")
    print(json.dumps(result, indent=2))
