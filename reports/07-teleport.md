# P07 · Corrected teleportation worked, the early contrast stayed near zero

**Physical observation.** [dcf10rt97ukc738t6f10](https://quantum.cloud.ibm.com/jobs/dcf10rt97ukc738t6f10) on ibm_kingston returned all 43,008 shots. Reported usage 14 seconds. [Protocol](../protocols/07-teleport.md) · [data](../results/p07-kingston/) · [analysis](../results/p07-kingston/analysis.json).

The two lossy interactions had early contrasts +0.000977 and 0. The primary mean T was +0.000488 [−0.002112, +0.003088] at the 99% block level. The ideal return predicts 4/15 ≈ 0.2667. Signed agreement with the intended seed was 0.99463. No screen flag.

| Observable | First interaction | Second interaction |
|---|---:|---:|
| Nominal excitation survival g | 0.5000 | 0.2500 |
| Measured survival in intended excited settings | 0.45378 | 0.25814 |
| Measured drain population in those settings | 0.51237 | 0.69076 |
| Mean A for X inputs | 0.49805 | 0.49886 |
| Ideal return A for X inputs | 0.25000 | 0.12500 |

The survival contrast was 0.19564 [0.15561, 0.23567]. The expected excitation parity was observed 91.15% of the time. The first survival value and second drain value differ from the ideal targets, consistent with imperfect feedforward and transport. These differences in downstream accuracy cannot be used as evidence of a return. The calibration checks do resolve the two intended interactions.

| Six-state test | Label accuracy | 99% block interval |
|---|---:|---:|
| Corrections physically applied | 0.94965 | [0.94189, 0.95742] |
| Corrections omitted, raw | 0.49577 | [0.48334, 0.50819] |
| Same uncorrected trials, decoded with U,V | 0.95074 | [0.94652, 0.95496] |

All planned controls passed. No shot was filtered. The last two rows are a concrete counterexample to interpreting success after classical decoding as an earlier physical signal. The original measured bits are identical in those rows. Only the decoding rule uses the two Bell records. There is no need to posit a backward channel to obtain this large difference.
