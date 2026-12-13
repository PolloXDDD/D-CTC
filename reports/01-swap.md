# P01 · The early read follows the seed

**Physical observation.** IBM Quantum job [dcf0movamn1s73as6l90](https://quantum.cloud.ibm.com/jobs/dcf0movamn1s73as6l90) on ibm_fez returned all 32,768 shots in 128 PUBs. Reported usage was 11 seconds. The job page can require account access. [Raw bitstrings](../results/p01-fez/shots.jsonl), [compiled circuits](../results/p01-fez/circuits.json) and [analysis](../results/p01-fez/analysis.json) are public here. The [test plan](../protocols/01-swap.md) preceded submission.

| Seed s | Routed w | Early A=1 | Final F=1 | Shots |
|---:|---:|---:|---:|---:|
| 0 | 0 | 36 | 146 | 8192 |
| 0 | 1 | 38 | 7981 | 8192 |
| 1 | 0 | 8137 | 148 | 8192 |
| 1 | 1 | 8134 | 8025 | 8192 |

Each signed contrast is twice the match rate minus one. The primary statistic also equals the difference in P(A=1) between w=1 and w=0.

| Compared bits | Signed contrast | 99% block interval |
|---|---:|---:|
| Early vs late setting (primary) | −0.000061 | [−0.002614, 0.002492] |
| Early vs seed | 0.988586 | [0.985437, 0.991736] |
| Final vs late setting | 0.958984 | [0.954550, 0.963419] |
| Selected source after SWAP vs early | 0.942444 | [0.937395, 0.947493] |
| Unselected source vs complement | 0.986328 | [0.983403, 0.989253] |

Both planned control thresholds passed. Early and routed bits agreed in 16,383 of 32,768 shots. The predeclared screen did not flag the result. The data are incompatible with the ideal unit-strength overwrite under the stated readout assumptions. They are consistent with a forward SWAP. The interval estimates sampling variation across 16 shuffled groups inside one job. A systematic bias shared by the groups would not be covered. No general exclusion of physical CTCs follows.

To recompute, run `python -m dctc.analyze results/p01-fez` in the repository root.
