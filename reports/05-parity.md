# P05 and P05r · No midpoint peak on either processor

Both physical QPUs completed the [same precommitted test](../protocols/05-parity.md). Each returned all 50,688 shots. The replication was performed on different hardware under the same vendor and investigation team.

| Device | Job | Reported use | H with 99% block interval |
|---|---|---:|---:|
| [ibm_fez](../results/p05-fez/) | [dcf0rnlorb1c738ugj20](https://quantum.cloud.ibm.com/jobs/dcf0rnlorb1c738ugj20) | 16 s | +0.00738 [−0.01997, +0.03473] |
| [ibm_kingston](../results/p05r-kingston/) | [dcf0s8dorb1c738ugjvg](https://quantum.cloud.ibm.com/jobs/dcf0s8dorb1c738ugjvg) | 17 s | −0.01063 [−0.03695, +0.01568] |

| Source p | Forward Y | Deutsch Y | Measured Y on fez | Measured Y on kingston |
|---:|---:|---:|---:|---:|
| 0 | 0.5 | 0 | 0.48785 | 0.49457 |
| 1/4 | 0.5 | 0.375 | 0.50738 | 0.48546 |
| 1/2 | 0.5 | 0.5 | 0.49805 | 0.48785 |
| 3/4 | 0.5 | 0.375 | 0.49479 | 0.50564 |
| 1 | 0.5 | 0 | 0.49349 | 0.50239 |

The primary H is close to the ordinary prediction of zero on each device. Neither approaches 1/2. Neither meets the eight separate midpoint comparisons required by the single-copy filtering test. Even perfect agreement at p=1/2 in isolation would not discriminate between the two hypotheses.

Z-seed permutation success was 0.96510 and 0.97214. The source checks gave Bell fidelity lower-bound estimates of 0.96832 [0.95788, 0.97875] and 0.97049 [0.96474, 0.97623], respectively, assuming the specified Pauli measurements on identically prepared sources. The E population spans were 0.98828 and 0.98893. All checks passed. These source checks are in separate circuits. They do not certify isolation of E from the hardware controller or the presence of entanglement in every trial.

A test based only on the shape of m(p) is sensitive to information leakage and duplicate sources. Our conclusion concerns the specific idealized link through these gates. It does not exclude a different mechanism or establish a bound on every possible alternative theory.
