"""Retrospective check of published oscilloscope traces of photonic time reflection."""

import argparse
import io
import json
import zipfile
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.signal import find_peaks

STORE = Path(__file__).resolve().parent / "data" / "p19-mirror"
URL = (
    "https://static-content.springer.com/esm/art%3A10.1038%2Fs41567-023-01975-y/"
    "MediaObjects/41567_2023_1975_MOESM2_ESM.zip"
)
SHA = "8b7f87b56a019870270f612bce00d0f15d45a163130982988456a0442ed79968"
TRACES = {
    "single": "1f_raw/tek0000.csv",
    **{f"tau_{ns}": f"3cd_raw/tau_{ns}.csv" for ns in (15, 25, 35)},
}
PERIOD = 5000


def read_scope(archive, member):
    """Use CH1, measured at port 1. Never read generated curves or execute archive files."""
    if member not in TRACES.values():
        raise ValueError("unexpected trace")
    source = archive.read("Time_Interface_Source_Data/" + member)
    lines = source.rstrip().splitlines()
    if (
        len(lines) != 100015
        or lines[14] != b"TIME,CH1,CH2,CH3"
        or not lines[6].startswith(b"Sample Interval,2e-10,")
    ):
        raise ValueError("unexpected oscilloscope headers or length")
    t, v = np.loadtxt(
        io.BytesIO(source), skiprows=15, delimiter=",", usecols=(0, 1), unpack=True
    )
    ticks = np.rint(t * 5e9).astype(int)
    if (
        not np.isfinite(v).all()
        or not np.allclose(t * 5e9, ticks, rtol=0, atol=1e-6)
        or not (np.diff(ticks) == 1).all()
    ):
        raise ValueError("invalid time base or voltage")
    return ticks / 5, v * 1000


def past_difference(t, v, lag):
    if not isinstance(lag, int) or lag < 0 or lag >= len(t) or len(t) != len(v):
        raise ValueError("bad lag or record length")
    if not lag:
        return t, v
    # No circular shift, padding, comparison to the future or invented first sample.
    return t[lag:], v[lag:] - v[:-lag]


def extrema(t, v, polarity, n, min_spacing=50):
    """Look everywhere before +500 ns, including all available pre-pulse samples."""
    end = np.searchsorted(t, 500)
    j = find_peaks(polarity * v[:end], height=0, distance=min_spacing)[0]
    if len(j) < n:
        raise ValueError("not enough extrema")
    best = sorted(j, key=lambda i: (-polarity * v[i], i))[:n]
    return [[float(t[i]), round(float(v[i]), 6)] for i in sorted(best)]


def study(t, v, n_input):
    pre = t < -30
    time_end = int(np.sum(pre))
    k = int(np.argmin(v[pre]))
    idx = np.arange(k % PERIOD, time_end, PERIOD)
    background = {}
    for lag in (PERIOD - 250, PERIOD, PERIOD + 250):
        a, b = v[lag:time_end], v[: time_end - lag]
        background[str(lag // 5)] = {
            "r": round(float(np.corrcoef(a, b)[0, 1]), 8),
            "rms_difference_mv": round(float(np.sqrt(np.mean((a - b) ** 2))), 6),
        }
    out = {
        "samples": len(t),
        "time_span_ns": [float(t[0]), float(t[-1])],
        "raw_pre_min_ns": float(t[k]),
        "same_phase_pre_mv": [round(float(q), 6) for q in v[idx]],
        "phase_ns": round(float(t[k] % 1000), 1),
        "pre_control_by_lag_ns": background,
        "measurements": [],
    }
    for cycles in range(10):
        tx, vx = past_difference(t, v, cycles * PERIOD)
        pos = extrema(tx, vx, 1, n_input)
        neg = extrema(tx, vx, -1, 2)
        region = vx[tx < -30]
        row = {
            "cycles_back": cycles,
            "positive_ns_mv": pos,
            "negative_ns_mv": neg,
            "pre_abs_max_around_median_mv": round(
                float(np.max(abs(region - np.median(region)))), 6
            ),
            "gap_ns": round(neg[0][0] - pos[-1][0], 1),
            "negative_peak_separation_ns": round(neg[1][0] - neg[0][0], 1),
        }
        out["measurements"].append(row)
    return out


def reduce_observations(blob):
    if sha256(blob).hexdigest() != SHA:
        raise ValueError("source archive hash mismatch")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        return {
            k: study(*read_scope(archive, f), 2 if k == "single" else 1)
            for k, f in TRACES.items()
        }


def summarize(record):
    result = {}
    if set(record) != set(TRACES):
        raise ValueError("incomplete acquisition")
    for name, trial in record.items():
        rows = trial["measurements"]
        if [v["cycles_back"] for v in rows] != list(range(10)):
            raise ValueError("incomplete lag sweep")
        base = rows[1]
        result[name] = {
            "lag_1_input_ns_mv": base["positive_ns_mv"],
            "lag_1_negative_ns_mv": base["negative_ns_mv"],
            "lag_1_gap_ns": base["gap_ns"],
            "lag_1_pre_max_mv": base["pre_abs_max_around_median_mv"],
            "lag_1_separation_ns": base["negative_peak_separation_ns"],
            "pre_r": trial["pre_control_by_lag_ns"]["1000"]["r"],
            "gap_range_ns": [fn(v["gap_ns"] for v in rows[1:]) for fn in (min, max)],
            "separation_range_ns": [
                fn(v["negative_peak_separation_ns"] for v in rows[1:])
                for fn in (min, max)
            ],
        }
        if name == "single":
            result[name]["small_large_then_large_small"] = sum(
                v["positive_ns_mv"][0][1] < v["positive_ns_mv"][1][1]
                and abs(v["negative_ns_mv"][0][1]) > abs(v["negative_ns_mv"][1][1])
                for v in rows
            )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Re-extract measurements from the publisher",
    )
    args = parser.parse_args()
    stored = json.loads((STORE / "measurements.json").read_text())
    if args.download:
        with urlopen(URL, timeout=60) as response:
            checked = reduce_observations(response.read())
        if checked != stored:
            raise ValueError("extracted measurements differ")
    summary = summarize(stored)
    if json.loads((STORE / "analysis.json").read_text()) != summary:
        raise ValueError("analysis differs")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
