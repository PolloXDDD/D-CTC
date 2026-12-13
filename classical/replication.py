"""Combine only the two new P24R files for the registered source comparison."""

import argparse
import json

from scipy.stats import binomtest

from . import atomic, atomic_recount


def results(git=False):
    groups = {}
    total = 0
    sample = 0
    for name in ("p24a", "p24b"):
        folder = atomic.FOLDER.parent / name
        summary = atomic.analyze(atomic.verify_files(folder, git))
        if any(summary["errors"].values()) or summary != json.loads(
            (folder / "analysis.json").read_text()
        ):
            raise ValueError("failed validation")
        counts = atomic_recount.check(folder)
        if counts != json.loads((folder / "recount.json").read_text()):
            raise ValueError("recount mismatch")
        n = counts["rows"] // 2
        k = counts["equal_route_first_pair_at_row_zero"]
        offset = counts["equal_route_first_pair_at_row_one"]
        total += k
        sample += n
        groups[name] = {
            "pairs": n,
            "same": k,
            "rate": k / n,
            "offset_one_pairs": n - 1,
            "offset_one_same": offset,
            "offset_one_rate": offset / (n - 1),
            "secondary_comparisons": summary["primary"],
        }
    pooled = atomic.exact(total, sample, 0.5)
    pooled["lower_p"] = float(binomtest(total, sample, 0.5, alternative="less").pvalue)
    pooled["passed_replication_criterion"] = pooled["lower_p"] <= 0.01
    return {"combined_new_only": pooled, "series": groups}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--git", action="store_true")
    print(json.dumps(results(p.parse_args().git), indent=2, allow_nan=False))
