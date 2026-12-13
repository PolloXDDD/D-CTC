# P08 · Switching a later random source changed the final record

**Physical observation.** [dcf127l97ukc738t6h3g](https://quantum.cloud.ibm.com/jobs/dcf127l97ukc738t6h3g) on ibm_marrakesh returned all 46,080 shots, reported usage 15 seconds. [Protocol and predictions](../protocols/08-late-coin.md) · [data](../results/p08-marrakesh/) · [analysis](../results/p08-marrakesh/analysis.json).

| Observable | Estimate | 99% block interval | Forward ideal | Averaged return | Branchwise return |
|---|---:|---:|---:|---:|---:|
| Δ(A) primary | +0.00990 | [−0.02071, +0.04050] | 0 | 0.5 | 0.5 |
| K(A) | −0.00156 | [−0.04864, +0.04551] | 0 | 0 | 1 |
| Δ(F) | +0.46953 | [+0.43812, +0.50094] | 0.5 | 0.5 | 0.5 |
| K(F) | +0.99766 | [+0.95335, +1.04196] | 1 | 1 | 1 |

The K statistic is a difference of two signed agreements and can range from −2 to 2. The B one-frequencies were 0.24857, 0.49453 and 0.73757. The corresponding U one-frequencies were 0.49095, 0.49733 and 0.49772. The measured high B setting was slightly below 0.75. The source response remains well resolved. Actual final write accuracy was 0.98872 and agreement on the vacated source was 0.93646. All checks passed.

Neither early statistic triggered follow-up. The controlled routing after the random reads was effective at the **final** record. No corresponding effect was resolved on the earlier one. The individual realization of B is unavailable before its measurement in the abstract program, but the settings are available to the hardware. Unlike P06 there is no externally committed within-shot record. The two tests therefore address different weaknesses.
