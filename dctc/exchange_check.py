"""Exploratory endpoint calibration of the measured exchange probability."""

import json
from math import pi, sin
from pathlib import Path

import numpy as np

from .evidence import estimate, p09, read_run


def exchange_check():
    stats = p09(read_run(Path(__file__).resolve().parents[1] / "results/p09-fez"))[
        "stats"
    ]
    val = {k: np.array(stats[f"Q_{k}"]["blocks"]) for k in (0, 1, 2, 4, 8)}
    result = {}
    for k in (1, 2, 4):
        eta = sin(k * pi / 16) ** 2
        calibrated = (val[k] - val[0]) / (val[8] - val[0])
        residual = val[k] - ((1 - eta) * val[0] + eta * val[8])
        result[str(k)] = {
            "ideal": eta,
            "normalized_by_block": estimate(calibrated),
            "residual_from_endpoints": estimate(residual),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(exchange_check(), indent=2))
