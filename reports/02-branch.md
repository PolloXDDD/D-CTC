# P02 · Branching changed the final read, with no detected early curvature

**Physical observation.** IBM Quantum [dcf0o55orb1c738ugeig](https://quantum.cloud.ibm.com/jobs/dcf0o55orb1c738ugeig), ibm_kingston. All 30,720 shots returned. Reported usage 11 seconds. [Preregistered design](../protocols/02-branch.md) · [raw shots](../results/p02-kingston/shots.jsonl) · [estimates by block](../results/p02-kingston/analysis.json).

| p | Early observed | Final observed | Ideal forward final | Ideal return, either read |
|---:|---:|---:|---:|---:|
| 0 | 0.49577 | 0.36296 | 0.375 | 0 |
| 1/4 | 0.49691 | 0.48747 | 0.500 | 0.500 |
| 1/2 | 0.49740 | 0.61084 | 0.625 | 0.667 |
| 3/4 | 0.49788 | 0.72331 | 0.750 | 0.750 |
| 1 | 0.49691 | 0.84342 | 0.875 | 0.800 |

Ideal forward early population is 0.5 throughout. A pointwise agreement could hide radically different mechanisms. At p=1/4 the observed final minus early gap is −0.00944 with a 99% block interval [−0.02382, 0.00494]. The intervention curve separates the hypotheses better. No equivalence is inferred from an interval including zero.

The primary early curvature was 0.000854 [−0.001877, 0.003586] versus the ideal return prediction 0.30. The final curvature was 0.004395 [−0.012384, 0.021173]. The final endpoint changes by seed were 0.94271 for s=0 and 0.01823 for s=1, both passing the checks. Signed early seed agreement was 0.98991. No screen flag.

The measured final response at high p is lower than the ideal forward value. For example, the p=1 estimate has a 99% block interval [0.82855, 0.85830]. This suggests ordinary nonideality worth quantifying, not an exact fit to a noiseless circuit. Assignment errors, relaxation during branching and gate errors are candidates. These data do not identify any one cause. The controller had the entire program and produced both records. Anomalies alone could not establish causal direction.

Recompute with `python -m dctc.analyze results/p02-kingston`.
