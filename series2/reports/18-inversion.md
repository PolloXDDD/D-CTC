# P18 · The stored bits followed the delay and the coding

**New physical measurements** from the [locked two-device intervention](../protocols/18-inversion.md). After measuring the three local outputs, the environment produced a word with at most one 1. The last operation either left it alone or inverted all three bits. The inverted ideal output must contain at least two ones. If the resulting distribution had returned to the entrance, the change in this majority indicator should have been visible in the earlier labels.

| Processor | IBM ID | Shots | Final QPU charge |
|---|---|---:|---:|
| [ibm_kingston](../data/p18-kingston/) | [dcf5acd97ukc738tddtg](https://quantum.cloud.ibm.com/jobs/dcf5acd97ukc738tddtg) | 49,152 | 18 s |
| [ibm_marrakesh](../data/p18r-marrakesh/) | [dcf5ad8m0k8s738nbnmg](https://quantum.cloud.ibm.com/jobs/dcf5ad8m0k8s738nbnmg) | 49,152 | 18 s |

No shot was excluded. The second provider download matched all 1,536 circuit instances and the complete bit files. The following are **differences of proportions**, with two-sided 99% within-job block intervals. Perfect return predicts +1 for the early contrast, given faithful local measurements. The ordinary hypothesis predicts 0.

| Contrast | ibm_kingston | ibm_marrakesh |
|---|---:|---:|
| Inversion effect on early majority | −0.00407 [−0.01295, 0.00482] | −0.00350 [−0.01299, 0.00599] |
| Inversion effect on final majority | +0.88228 [0.87787, 0.88670] | +0.87508 [0.86561, 0.88456] |
| Paired late minus early effect | +0.88635 [0.87553, 0.89718] | +0.87858 [0.86785, 0.88932] |
| Delay by storage code interaction, early majority | +0.16162 [0.13839, 0.18485] | +0.20996 [0.19269, 0.22723] |

The new intervention effectively changed the final support and did not produce a resolved early effect. The whole three-bit output obeyed the programmed environment on 85.45% and 82.39% of shots. The six marginal coin frequencies ranged from 0.49355 to 0.51674. The preset control thresholds passed. Several coin means show small offsets from exact fairness. The primary support argument does not require fair coins.

## A reversible coding intervention exposes a storage effect

The temporary inversion was undone before observing the logical local outputs. It leaves the ideal logical function unchanged while reversing what a decaying stored excitation means. We varied the physical wait by 8,192 device ticks. At 4 ns per tick this added 32.768 microseconds.

| Storage condition | Early majority on kingston | Early majority on marrakesh |
|---|---:|---:|
| Standard, no extra wait | 0.48592 | 0.48779 |
| Inverted, no extra wait | 0.50798 | 0.50716 |
| Standard, extra wait | 0.40503 | 0.37956 |
| Inverted, extra wait | 0.58870 | 0.60889 |

Both standard short-wait values are close to 0.48535, the original P17 on-chip result. On both machines the longer wait increased the difference in the predicted direction. This reproducible positive control is distinct from the question of a return.

## Additional checks made after acquisition

Apply the protocol's simple ground-state decay calculation to the calibration snapshots of the three storage qubits on each machine. Starting from half occupation gives expected interactions of 0.17584 and 0.19964, both inside the measured intervals. Using the observed short-wait means as the initial occupations gives 0.17362 and 0.19695 respectively. The calculation captures a scale. Some individual long-wait one-frequencies miss their predictions by up to 0.0393. Systematic drift, correlated errors, a changing calibration, excitation and readout can affect this comparison. No unique attribution of the full P17 deviation is established.

A second diagnostic compares the early contrast x with the observed late contrast y. If the measured early distribution were a mixture of a common preparation and a fraction λ of the measured later distribution, with faithful label recovery, x=λy. We computed a **descriptive signed ratio**, leaving estimates below zero visible. We inverted a paired Student test on x−λy using 12 block pairs per device, with two-sided 99.5% Fieller intervals for nominal 99% simultaneous coverage over these two devices.

| Device | Observed ratio | Interval |
|---|---:|---:|
| ibm_kingston | −0.00461 | [−0.01593, 0.00673] |
| ibm_marrakesh | −0.00400 | [−0.01628, 0.00817] |

Both intervals contain zero. They assume an appropriate block model and the specific observable. The limits are not universal percentages of time travel. The coding result itself demonstrates how hazardous it would be to assume noiseless recovery of a latent input. The [geometric-mixture counterexample](../../theory/boundaries.md) also explains why even a positive mixture coefficient could have an ordinary cause.

[Primary analysis](../cycle.py) · [additional code](../diagnostics.py) · [diagnostic data](../data/cycle-diagnostics.json) · [kingston estimates](../data/p18-kingston/analysis.json) · [marrakesh estimates](../data/p18r-marrakesh/analysis.json). Recompute the post-acquisition checks with `python -m series2.diagnostics`.

## A bound that does not assume a mixture

The following is a post-acquisition consequence of the paired contrast. Let Pᵣ and Qᵣ be the distributions of the reconstructed early word and the measured late word under final intervention r. Average equally over storage code and delay. Let m be the majority event and define the discrepancy G=[Q₁(m)−Q₀(m)]−[P₁(m)−P₀(m)]. Since total variation is the supremum of the absolute difference in event probabilities,

    |G|/2 ≤ (TV(P₁,Q₁)+TV(P₀,Q₀))/2.

This gives a direct lower bound on the mean entrance–exit discrepancy in **recorded distributions**. Using the positive lower endpoints of the paired 99% intervals above yields 0.43776 for kingston and 0.43392 for marrakesh, rounded down. Coverage is per device under the block assumptions. No inversion of a noise channel or assumption of independent shots within a block is involved.

Suppose an underlying label distribution at each end could differ in total variation from its record by at most εᵢₙ and εₒᵤₜ averaged over the two settings. The triangle inequality reduces these limits by εᵢₙ+εₒᵤₜ, floored at zero. If both errors were known to be at most 0.10 the corresponding lower limits would still exceed 0.23. We have no uniform certification of those two errors. This is a sensitivity calculation. A nonlinear decoder, record damage, or a hypothesis in which these words do not observe the carrier requires a separate model. The result does not convert a small early contrast into proof of universal chronology protection.
