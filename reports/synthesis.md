# Physical D-CTC search · First experimental series

**Conclusion on 13 December 2026.** We did not establish a physical return channel or a Deutsch closed timelike curve. The measured control operations worked well enough to distinguish the specific ideal responses targeted by the screens. The primary observations remained near the forward predictions. This tests the chosen interfaces and boundary conjectures. It is not a proof that all future theories forbid closed timelike curves.

## What was done

Fourteen IBM Quantum jobs completed on three processors. The study retained 517,376 classified shots across 4,400 submitted circuit instances, including replicates. No quantum simulator, estimated fixed state, postselection, error mitigation, or classical iteration to a fixed point supplied the experimental observations. The hardware executed gate sequences, measurements and conditional operations. Predictions were derived separately. A proposed physical closure is an extra hypothesis in every protocol.

| Device | Jobs | Circuit instances | Shots | Final QPU seconds |
|---|---:|---:|---:|---:|
| ibm_fez | 6 | 1,456 | 174,592 | 61 |
| ibm_kingston | 5 | 1,648 | 202,240 | 68 |
| ibm_marrakesh | 3 | 1,296 | 140,544 | 47 |
| **Total** | **14** | **4,400** | **517,376** | **176** |

The [job index](../results/jobs.csv) pairs the first GitHub push of each protocol with IBM submission and completion times. The plan pushes precede all 14 submissions. This is a publicly timestamped sequence of tests, not formal third-party preregistration. Follow-ups were chosen as earlier findings became available. The [audit code](../dctc/audit.py) independently retrieved each stored program from IBM, matched all emitted OpenQASM listings in their submitted order, and reconstructed each raw file byte for byte from fresh downloads. This is an integrity check by the same investigators. It cannot establish every physical microwave pulse or independently certify the provider.

## Main outcomes

Intervals below are pointwise 99% Student intervals over shuffled complete groups in one run. Predictions in the final column assume a full, noiseless return at the explicitly chosen boundary. The quantities have different units and normalizations.

| Test | Observed primary value | 99% interval | Forward | Full return |
|---|---:|---:|---:|---:|
| [P01 routed late SWAP](01-swap.md) | −0.00006 | [−0.00261, 0.00249] | 0 | 1 |
| [P02 stationary curvature](02-branch.md) | 0.00085 | [−0.00188, 0.00359] | 0 | 0.30000 |
| [P03 discrimination](03-coherent.md) | 0.49569 | [0.48288, 0.50850] | 0.5 | 1 |
| [P05 parity, fez](05-parity.md) | 0.00738 | [−0.01997, 0.03473] | 0 | 0.5 |
| [P05r parity, kingston](05-parity.md) | −0.01063 | [−0.03695, 0.01568] | 0 | 0.5 |
| [P06 external challenge](06-temporal.md) | 0.00232 | exact two-sided p=0.79614 | 0 | 1 |
| [P07 damped teleportation](07-teleport.md) | 0.00049 | [−0.00211, 0.00309] | 0 | 0.26667 |
| [P08 delayed switch](08-late-coin.md) | 0.00990 | [−0.02071, 0.04050] | 0 | 0.5 |
| [P09 coherent memory](09-exchange.md) | 0.00599 | [−0.02534, 0.03732] | 0 | 1 |
| [P10 finite probe](10-probe.md) | −0.00130 | [−0.02976, 0.02716] | 0 | 0.33023 |
| [P11 repeat, fez](11-repeat.md) | 0.00098 | [−0.01887, 0.02083] | 0 | 1 |
| [P11r repeat, kingston](11-repeat.md) | 0.00762 | [−0.00766, 0.02289] | 0 | 1 |

[P04](04-loss.md) is a diagnostic experiment without a full-return primary endpoint. It repeated the P02 high-setting loss, found no resolved extra deficit from routing dynamically instead of statically, and measured an additional 0.06576 loss after 16.384 μs of added idle time. This is consistent in scale with the independently reported relaxation times.

## What distinguished the controls

1. **Equality of populations can mislead.** At p=1/4 in P02, a forward circuit gives exactly equal ideal input and output populations after balancing the seeds. The measured gap includes zero within its interval. The rest of the curve disagrees with the candidate nonlinear response.
2. **A later record can improve an inference without modifying an earlier record.** The same P07 trials yield 49.58% raw and 95.07% decoded success after accounting for the Bell bits. This is expected forward behavior.
3. **Time ordering and coherent continuity were tested separately.** In P06 GitHub recorded the early outcomes 105 s before the scheduled signed challenge. The later write worked at 98.03% accuracy. Early agreement was 50.12%. This excludes a consistently registered full overwrite for that particular across-reset rule. P08 kept one shot intact and changed the source of the write. The final records responded strongly, while the earlier records showed neither the predicted marginal shift nor a single-shot correlation.
4. **A selected deviation failed to reproduce.** P09's largest positive angle-specific alignment was +0.04167. Its unadjusted two-sided t probability was 0.02254 among five settings. Both P11 repeats resolved the positive physical exchange control and returned memory alignments near zero. The original result remains in the record.

## Statistical stress check

This [additional analysis](../results/sensitivity.csv) was defined after data collection. For the 11 block-based primary contrasts let u=(observed−forward)/(full return−forward). This is just a rescaling. It is not a common physical coupling, a detection probability or an estimate of a universal fraction of time travel. We constructed two-sided Bonferroni intervals with nominal simultaneous coverage of at least 99% across those 11 estimates if the individual Student models hold. All contain zero. Their largest upper endpoint is 0.1208 on this normalized scale. All are far below 1. Neither correlated drift nor preparation leakage is bounded by this calculation.

The additional Holm check uses 11 two-sided Student probabilities for the forward values plus the single exact conditional probability from P06. The smallest raw primary p is about 0.170. No primary survives a familywise 1% test. This does not turn absence of a detection into proof of a zero effect. The family was assembled retrospectively and excludes secondary controls. The original per-test decisions remain visible.

Each IBM timing record contains one execution chunk covering all submitted instances for that job, listed in manifest order. The chunk is not a time stamp for each shot. Complete randomized groups measure within-job variation. They are not distinct calibrations or laboratory replications. Ordinary time-dependent errors and common control effects can exceed these error bars. The strongest temporal result uses the precommitted observations and an exact conditional sign distribution instead of treating 16,384 bits as independent choices.

## Scientific boundary

No tested operation created an independently observable path from an output into the same input event. There is no demonstration of a closed timelike worldline. The [theoretical analysis](../theory/boundaries.md) gives constructive ordinary explanations of several appealing signatures. The [next experiment](../theory/next-experiment.md) identifies the physical capabilities still missing and how to test them if available. [Literature and hardware references](../theory/sources.md) give the context and limitations.
