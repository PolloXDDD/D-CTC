"""Descriptive family sensitivity, deliberately separate from the primary analyses."""

import json
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.stats import t

from .chronology import exported
from .evidence import estimate

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

# Only the full, noiseless, architecture-specific endpoint predictions.
G = 0.25
PROBE = sum((1 - G) * sin(a) / (1 + G**1.5 * cos(a)) for a in (pi / 12, pi / 4)) / 2
MODELS = {
    "p01-fez": ("A_vs_w", 0, 1),
    "p02-kingston": ("D_A", 0, 0.30),
    "p03-marrakesh": ("accuracy_Z", 0.5, 1),
    "p05-fez": ("H", 0, 0.5),
    "p05r-kingston": ("H", 0, 0.5),
    "p07-kingston": ("T", 0, 4 / 15),
    "p08-marrakesh": ("delta_A", 0, 0.5),
    "p09-fez": ("A_positive", 0, 1),
    "p10-marrakesh": ("weak_X", 0, PROBE),
    "p11-fez": ("A_1", 0, 1),
    "p11r-kingston": ("A_1", 0, 1),
}


def family():
    rows = []
    for name, (key, fwd, returning) in MODELS.items():
        stats = json.loads((RESULTS / name / "analysis.json").read_text())["stats"][key]
        block = np.array(stats["blocks"])
        normalized = (block - fwd) / (returning - fwd)
        interval = estimate(normalized, level=1 - 0.01 / len(MODELS))
        se = normalized.std(ddof=1) / sqrt(len(normalized))
        p = float(2 * t.sf(abs(interval["mean"] / se), len(block) - 1))
        rows.append(
            {
                "run": name,
                "quantity": key,
                "forward": fwd,
                "full_return": returning,
                "measured": stats["mean"],
                "block_99_low": stats["lo"],
                "block_99_high": stats["hi"],
                "normalized": interval["mean"],
                "family_low": interval["lo"],
                "family_high": interval["hi"],
                "ordinary_two_sided_p": p,
            }
        )
    # Add the exact conditional test to the multiplicity analysis of nulls only.
    temporal = json.loads((RESULTS / "p06-temporal.json").read_text())
    rows.append(
        {
            "run": "p06-paired",
            "quantity": "signed_alignment",
            "forward": 0,
            "full_return": 1,
            "measured": temporal["signed_alignment"],
            "block_99_low": "",
            "block_99_high": "",
            "normalized": temporal["signed_alignment"],
            "family_low": "",
            "family_high": "",
            "ordinary_two_sided_p": temporal["exact_two_sided_p"],
        }
    )
    previous = 0.0
    for i, row in enumerate(sorted(rows, key=lambda r: r["ordinary_two_sided_p"])):
        previous = min(
            1.0, max(previous, (len(rows) - i) * row["ordinary_two_sided_p"])
        )
        row["holm_p"] = previous
    return rows


if __name__ == "__main__":
    print(exported(family()), end="")
