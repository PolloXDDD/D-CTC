# P20 · Preserving individual inputs and breaking their correlations

**New IBM measurements.** The [protocol](../protocols/20-ensemble.md) uses product and Bell preparations with the same averaged joint density matrix. No incoming fixed state was computed or loaded. The primary gap was small on both processors. We found a substantial additional error in a reference readout on one processor.

## Acquisition

| Run | IBM identifier | Returned shots | QPU seconds |
|---|---|---:|---:|
| [Rejected packing on kingston](../data/p20-kingston/failure.json) | dcfcg6torb1c738v1sl0 | 0 | 2 initially pending |
| [ibm_kingston](../data/p20-kingston-v2/) | [dcfcgt5orb1c738v1tpg](https://quantum.cloud.ibm.com/jobs/dcfcgt5orb1c738v1tpg) | 46,080 | 16 |
| [ibm_fez](../data/p20r-fez/) | [dcfch8lorb1c738v1u60](https://quantum.cloud.ibm.com/jobs/dcfch8lorb1c738v1u60) | 46,080 | 15 |

The first submission failed with IBM error 1520. The 1,440-item program could not fit a shot loop of 1,000. The [amendment](https://github.com/PolloXDDD/D-CTC/commit/94b3f1f6b150754db9954c2747a533129e7c14fb) was pushed at 16:31:40 UTC, before either successful job. The revised Kingston circuit dictionary was byte-identical to the original one. The job now used 960 items in eight blocks, with 48 shots each. All 1,920 successful program listings and all classified outcomes agreed with a fresh provider download. The error is kept outside successful-job totals.

## Primary result

Write L for the signed correlation of the reference and the ordinary output. The gap G is L on the product input ensemble minus L on the entangled input ensemble. A common linear operation predicts 0. The hypothesized separate closure on each assigned preparation predicts 1 at full exchange and 1/2 at half exchange. The intervals below are two-sided 99% Student intervals over eight blocks, calculated separately per device.

| Quantity | ibm_kingston | ibm_fez |
|---|---:|---:|
| Product L at full exchange | 0.02127 | 0.01519 |
| Bell L at full exchange | −0.00217 | −0.00521 |
| **Full exchange G** | **0.02344 [−0.05292, 0.09980]** | **0.02040 [−0.03516, 0.07596]** |
| Half exchange G | 0.02170 [−0.06159, 0.10500] | −0.00304 [−0.04578, 0.03970] |
| Identity G | −0.00521 | 0.00434 |
| Two-exchange echo G | −0.01345 | −0.00347 |
| Full minus identity G | 0.02865 | 0.01606 |
| Seed transfer at full exchange | 0.55946 | 0.55100 |
| Bell fidelity lower-bound estimate | 0.80859 | 0.95443 |

All six specified control checks passed on each machine. Both primary intervals include zero and exclude 1. The secondary half-exchange intervals also exclude the separate-closure prediction. Applying the Deutsch equation to the *averaged* ordinary input would give **no gap**. That convention remains indistinguishable on this score alone. The upstream seed clearly reached the observed output. Neither job identified a physical link to the past.

## A reference anomaly

After the primary analysis we compared known product labels to the measurements on E in arms 0–3. In the ideal circuit E never interacts after it controls the initial CX. No postselection was used. The signed error asymmetry is the error for tag 1 minus that for tag 0.

| Device | Errors when 0 expected | Errors when 1 expected | Asymmetry, 99% block interval |
|---|---:|---:|---:|
| kingston | 182/9,216 | 1,533/9,216 | 0.14659 [0.13361, 0.15958] |
| fez | 4/9,216 | 128/9,216 | 0.01345 [0.00869, 0.01822] |

On kingston, the one-tag error varied between 15.3% and 17.9% across blocks, and between 16.0% and 17.4% across arms, including the identity. The reference's calibration snapshot reported a readout error of 0.00525. A program-level error combines state preparation, CX, idling, reset and readout. A calibration at a different time need not match it. This is a reason to test the reference directly, including reversing its label before measurement and varying the wait. It is not evidence of a closed causal path.

[Primary code](../ensemble.py) · [reference audit](../refaudit.py) · [block diagnostics](../data/p20-reference.json) · [independent parity recount](../../tests/test_ensemble.py). Run `python -m series2.refaudit` to repeat the post-acquisition comparison.
