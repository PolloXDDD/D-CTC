# P10 · The pointer responds after the drive

**Physical observation.** IBM [dcf15oom0k8s738n57sg](https://quantum.cloud.ibm.com/jobs/dcf15oom0k8s738n57sg) on ibm_marrakesh returned all 57,600 shots and reported 19 seconds. [Protocol with back-action](../protocols/10-probe.md) · [all data](../results/p10-marrakesh/) · [block estimates](../results/p10-marrakesh/analysis.json).

| Probe angle | X before drive | Return prediction | X after drive | Forward after-drive target | X before, C also read |
|---|---:|---:|---:|---:|---:|
| 15° | +0.00156 | 0.17320 | 0.15417 | 0.19411 | 0.00000 |
| 45° | −0.00417 | 0.48726 | 0.48281 | 0.53033 | 0.00313 |
| 90° | +0.01406 | 0.75000 | 0.70625 | 0.75000 | 0.01198 |

The primary mean at 15° and 45° was −0.001302 [−0.029761, +0.027157] (99% block interval). The hypothesized mixed return gives +0.330232. No primary flag. The pre-drive Z readings were −0.00365, +0.00781 and +0.01146, compared with ideal return values of −0.08365, −0.17227 and 0. The 90° Z setting alone would have no resolving power.

The early-meter arm with an additional direct receiver measurement gave signed final X=0.73698 [0.71105, 0.76291]. The mean drain frequency across the unmonitored and opposite-order arms was 0.36892 [0.36285, 0.37500], close to the nominal 0.375. All preset controls passed.

The after-drive responses are attenuated relative to theory. In particular the 15° and 90° intervals end just below their ideal values. Even those controls show a clear nonzero response when the drive comes first. This makes inadequate sensitivity of the meter alone an unlikely explanation for the null in this finite-strength protocol. It does not test a singular effect exactly at zero measurement coupling. Distinct measurement strengths change the boundary map. There is no justification for silently combining them into a single measured state.
