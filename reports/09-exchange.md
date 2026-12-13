# P09 · Excitations moved while the stored label stayed independent

**Physical observation.** IBM job [dcf13uvamn1s73as79ng](https://quantum.cloud.ibm.com/jobs/dcf13uvamn1s73as79ng) on ibm_fez. All 46,080 shots retained, 15 seconds reported. [Protocol](../protocols/09-exchange.md) · [measurements](../results/p09-fez/) · [analysis](../results/p09-fez/analysis.json).

| k in θ=kπ/16 | Ideal transfer η | Memory alignment A | Twice the flip rate Q | Direct phase J | Echo phase J |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | +0.01979 | 0.04323 | 0.93125 | |
| 1 | 0.03806 | +0.04167 | 0.08073 | 0.91979 | |
| 2 | 0.14645 | −0.01302 | 0.19896 | 0.85833 | |
| 4 | 0.50000 | +0.01458 | 0.51302 | 0.63802 | 0.89010 |
| 8 | 1 | −0.01927 | 1.02188 | 0.03385 | 0.87552 |

The primary mean of A at strictly positive strengths was 0.005990 with a 99% block interval [−0.02534, 0.03732]. The full-return value would be 1. The largest individual positive score, at k=1, was 0.04167 [−0.00715, 0.09048]. It does not grow with strength as the partial-return ansatz would predict. No primary flag. The measured transfer span was 0.97865 and the echo gain was 0.84167, passing both checks. Q is twice a frequency and can be larger than one.

## Exploratory loss check

At zero programmed angle, Q was 0.04323 [0.02920, 0.05726]. The compiled zero-angle exchange retains its four CZs, in addition to the CZ used by the memory tag. A zero net ideal exchange is therefore not a zero-error reference. We tested an affine offset and scale model on the three interior angles by forming Q(k)−[(1−η)Q(0)+ηQ(8)] inside each block.

| k | Residual | 99% interval | Mean blockwise (Q−Q₀)/(Q₈−Q₀) |
|---|---:|---:|---:|
| 1 | +0.00025 | [−0.02505, 0.02556] | 0.03830 |
| 2 | +0.01241 | [−0.01912, 0.04394] | 0.15932 |
| 4 | −0.01953 | [−0.07687, 0.03780] | 0.48089 |

This simple calibration describes the scale of the observed offsets. It does not prove a unique noise mechanism. The endpoints were chosen after seeing the data, and the raw primary conclusion does not use this calibration. Recompute with `python -m dctc.exchange_check`. The [diagnostic file](../results/p09-fez/diagnostic.json) includes each block.
