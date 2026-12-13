# P23 · A strong seed response and no resolved third harmonic

**New physical experiment.** [Job dcfcotfamn1s73asobl0](https://quantum.cloud.ibm.com/jobs/dcfcotfamn1s73asobl0) used the two sites 144 and 143 on ibm_fez. It returned 36,864 shots across 768 circuit instances, with 13 seconds of reported QPU time. Only the ordinary output was measured. [Locked protocol](../protocols/23-harmonic.md) · [all data](../data/p23-fez/) · [code](../harmonic.py).

The hypothesized return of the unmeasured carrier predicts a cubic dependence −sin(θ)cos²(θ) on the single input angle, independent of both the excitation exchange phase and the upstream seed. It gives a third sine coefficient of −0.25. Any common linear operation on the single input has third coefficient zero. All eight angles and both signs of each input control were balanced within each block.

| Coefficient | Estimate | 99% block interval | Ideal forward | Ideal full boundary |
|---|---:|---:|---:|---:|
| **Direct X, third sine** | **−0.01638** | **[−0.06639, 0.03363]** | 0 | −0.25 |
| Direct X, first sine | −0.01768 | [−0.05760, 0.02223] | 0 | −0.25 |
| Direct Z, first cosine | −0.02393 | [−0.08496, 0.03710] | 0 | 1 |
| Signed seed control | 0.95035 | [0.92799, 0.97270] | 1 | 0 |
| Inverse echo X, first sine | 0.92965 | [0.90946, 0.94985] | 1 | 1 |
| Inverse echo X, third sine | 0.00257 | [−0.02741, 0.03254] | 0 | 0 |

The signed seed response and the restored first harmonic after the inverse gate show that both the exchange and the angular readout worked. The three control thresholds passed. The 99% interval for the primary coefficient includes 0 and excludes −0.25. For the four (phase,seed) sign pairs in lexicographic order, the third coefficients were −0.02429, +0.00626, −0.01492 and −0.03258. Each descriptive interval included zero.

## Additional comparison with a single-copy filter

The [six-angle inequality](../protocols/23-harmonic.md) gives a nonpositive margin for a fixed acceptance operation on one prepared copy. The measured margin was −0.03391. A simultaneous lower bound was −0.22670. The ideal return prediction for this margin would be +0.35355. The experiment does not resolve a violation. No postselection was used.

Every observation is included. The [per-angle means and blocks](../data/p23-fez/analysis.json) can be rechecked directly with the [second decoder](../../tests/test_harmonic.py). This comparison depends on a common angle-independent instrument. The processor controller knows the angle. No time-reversed physical path was identified. The sign reversal applies to a coupling, and the echo is performed later in the run.
