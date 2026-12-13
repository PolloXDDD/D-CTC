"""Replay locked contrasts from raw hardware data without IBM access."""

import argparse
import json
from pathlib import Path

from series2 import cycle, discrimination, ensemble, harmonic, reference, split, turn

from . import evidence

ANALYSES = {
    "p01": evidence.p01,
    "p02": evidence.p02,
    "p03": evidence.p03,
    "p04": evidence.p04,
    "p05": evidence.p05,
    "p05r": evidence.p05,
    "p07": evidence.p07,
    "p08": evidence.p08,
    "p09": evidence.p09,
    "p10": evidence.p10,
    "p11": evidence.p11,
    "p11r": evidence.p11,
    "p13": split.analyze,
    "p13r": split.analyze,
    "p17": cycle.analyze,
    "p18": cycle.diagnosis,
    "p18r": cycle.diagnosis,
    "p20": ensemble.analyze,
    "p20r": ensemble.analyze,
    "p21": reference.analyze,
    "p23": harmonic.analyze,
    "p26": discrimination.analyze,
    "p27": turn.analyze,
}


def analyze(folder):
    folder = Path(folder)
    protocol = json.loads((folder / "manifest.json").read_text())["protocol"]
    data = ANALYSES[protocol](evidence.read_run(folder))
    return json.dumps(data, indent=2, allow_nan=False) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(analyze(args.folder), end="")
