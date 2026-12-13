"""Export public PUB counts from raw shots using only the standard library."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"


def write_counts(file, root=ROOT):
    folders = sorted(p.parent for p in root.glob("*/shots.jsonl"))

    def get_manifest(p):
        return json.loads((p / "manifest.json").read_text())

    params = sorted({key for p in folders for key in get_manifest(p)["circuit_key"]})
    columns = [
        "run",
        "pub",
        "block",
        *params,
        "register_high_to_low",
        "outcome_decimal",
        "count",
    ]
    w = csv.DictWriter(file, fieldnames=columns, lineterminator="\n")
    w.writeheader()
    for folder in folders:
        d = get_manifest(folder)
        with (folder / "shots.jsonl").open() as f:
            for i, (line, row) in enumerate(zip(f, d["schedule"], strict=True)):
                values = Counter(int(x, 2) for x in json.loads(line)["bitstrings"])
                for outcome, n in sorted(values.items()):
                    w.writerow(
                        {
                            "run": folder.name,
                            "pub": i,
                            **row,
                            "register_high_to_low": d["bits_low_to_high"][::-1],
                            "outcome_decimal": outcome,
                            "count": n,
                        }
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--second-series",
        action="store_true",
        help="recount the second series of IBM jobs",
    )
    opts = parser.parse_args()
    write_counts(
        sys.stdout, ROOT.parent / "series2" / "data" if opts.second_series else ROOT
    )
