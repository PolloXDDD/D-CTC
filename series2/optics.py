"""Reduce a published quantum SWITCH experiment. The offline path is stdlib only."""

import argparse
import csv
import io
import json
import statistics
import tarfile
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent / "data" / "p16-switch"
ARCHIVE = "https://zenodo.org/api/records/8171117/files/Archiv.tar.gz/content"
SHA = "caf46e50e017396210db7ebfc9dd9375f58364bb620da3263bf65be44a4599b5"
FIELDS = ("set", "run", "i", "j", "com", "acom", "dark_com", "dark_acom", "triggers")


def read_file(archive, tag):
    import h5py

    raw = archive.extractfile("datastore_" + tag + ".h5").read()
    with h5py.File(io.BytesIO(raw), "r") as fp:
        frame = fp["df"]
        arrays = {}
        for n in (0, 1):
            fields = frame[f"block{n}_items"][...].tolist()
            values = frame[f"block{n}_values"][...].T.tolist()
            for name, v in zip(fields, values, strict=True):
                arrays[name.decode("ascii")] = v
        for k in range(156):

            def total(port, k=k):
                return arrays["cc_h_" + port][k] + arrays["cc_v_" + port][k]

            trigger = arrays["triggers_com"][k]
            if trigger != arrays["triggers_acom"][k] or trigger <= 0:
                raise ValueError("unexpected herald normalization")
            yield (
                tag,
                arrays["run"][k],
                arrays["i"][k],
                arrays["j"][k],
                total("com"),
                total("acom"),
                total("com_dark"),
                total("acom_dark"),
                trigger,
            )


def obtain(path=None):
    if path:
        packet = path.read_bytes()
    else:
        with urlopen(ARCHIVE, timeout=35) as r:
            packet = r.read(1000000)
    if sha256(packet).hexdigest() != SHA:
        raise ValueError("incorrect optical archive version")
    stream = io.StringIO()
    output = csv.writer(stream, lineterminator="\n")
    output.writerow(FIELDS)
    with tarfile.open(fileobj=io.BytesIO(packet), mode="r:gz") as tf:
        for tag in ("H", "P"):
            output.writerows(sorted(read_file(tf, tag)))
    return stream.getvalue()


def ratio(x, y, commuting, scale):
    return (x * scale if commuting else y) / (x * scale + y)


def promised():
    # Identity followed by X,Y,Z and the six axes specified by Eq. (59).
    directions = [
        (0, 0, 0),
        (1, 0, 0),
        (0, 1, 0),
        (0, 0, 1),
        (1, 1, 0),
        (1, -1, 0),
        (1, 0, 1),
        (1, 0, -1),
        (0, 1, 1),
        (0, 1, -1),
    ]
    return {
        (i, j)
        for i, u in enumerate(directions)
        for j, v in enumerate(directions)
        if i == j or sum(x * y for x, y in zip(u, v, strict=True)) == 0
    }


def analyze(contents):
    runs = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(contents)):
        label = row["set"] + row["run"]
        pair = int(row["i"]), int(row["j"])
        if pair in runs[label]:
            raise ValueError("duplicate operation pair")
        runs[label][pair] = tuple(
            float(row[k]) / float(row["triggers"])
            for k in ("com", "acom", "dark_com", "dark_acom")
        )
    if set(runs) != {"H0", "H1", "H2", "P0", "P1", "P2"}:
        raise ValueError("missing acquisition")
    if any(set(row) != promised() or len(row) != 52 for row in runs.values()):
        raise ValueError("unexpected operation")
    fit = {}
    scores = []
    raw = []
    global_fit = []
    pairs = defaultdict(list)
    dark_test = []
    for name, row in sorted(runs.items()):
        x = [v[0] for v in row.values()]
        y = [v[1] for v in row.values()]
        slope, offset = statistics.linear_regression(x, y)
        scale = -slope
        run = []
        for (i, j), (c, a, dc, da) in sorted(row.items()):
            co = i == j or i == 0 or j == 0
            raw.append(ratio(c, a, co, 1))
            global_fit.append(ratio(c, a, co, 2.3095))
            dark_test.append(ratio(c - dc, a - da, co, scale))
            w = ratio(c, a, co, scale)
            scores.append((w, name, i, j))
            run.append(w)
            pairs[i, j].append(w)
        fit[name] = {
            "relative_efficiency": scale,
            "intercept": offset,
            "mean_success": statistics.mean(run),
            "minimum": min(run),
            "maximum": max(run),
        }
    return {
        "settings": len(scores),
        "pairs": len(pairs),
        "runs": fit,
        "unscaled_mean": statistics.mean(raw),
        "unscaled_minimum": min(raw),
        "example_scale_mean": statistics.mean(global_fit),
        "example_scale_min": min(global_fit),
        "per_run_mean": statistics.mean(t[0] for t in scores),
        "minimum_run_and_pair": list(min(scores)),
        "maximum_run_and_pair": list(max(scores)),
        "minimum_six_run_pair_mean": min(statistics.mean(x) for x in pairs.values()),
        "extra_dark_subtraction_outside_unit_interval": sum(
            not 0 <= x <= 1 for x in dark_test
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--download", action="store_true", help="verify from Zenodo, requires h5py"
    )
    group.add_argument("--archive", type=Path, help="local archive, requires h5py")
    parser.add_argument(
        "--save",
        action="store_true",
        help="create new tables without replacing existing files",
    )
    args = parser.parse_args()
    file = ROOT / "ports.csv"
    values = obtain(args.archive) if args.download or args.archive else file.read_text()
    result = analyze(values)
    if args.save:
        ROOT.mkdir(exist_ok=True, parents=True)
        with file.open("x") as out:
            out.write(values)
        with (ROOT / "analysis.json").open("x") as out:
            out.write(json.dumps(result, indent=2) + "\n")
    elif file.read_text() != values:
        raise ValueError("source reduction differs")
    print(json.dumps(result, indent=2))
