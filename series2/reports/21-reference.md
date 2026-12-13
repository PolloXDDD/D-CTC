# P21 · The large error followed the final reference label

**New hardware control.** IBM [dcfcjltorb1c738v215g](https://quantum.cloud.ibm.com/jobs/dcfcjltorb1c738v215g) on ibm_kingston, 36,864 shots, 768 circuit instances, 14 QPU seconds. We retained the full record. Re-downloading reproduced all listings and the exact bit file. [Prespecified comparison](../protocols/21-reference.md) · [measurements](../data/p21-kingston/) · [block results](../data/p21-kingston/analysis.json).

Let b be the label stored during the interaction and t the label expected on the E detector. The signal is the probability of reading the wrong t. These are all four settings for the two routes that keep the reference on its site, 3,072 shots per cell.

| b | t | Last inversion | No extra wait | Extra 32.768 µs |
|---:|---:|---|---:|---:|
| 0 | 0 | No | 0.01855 | 0.01888 |
| 0 | 1 | Yes | 0.15885 | 0.15430 |
| 1 | 0 | Yes | 0.03060 | 0.10710 |
| 1 | 1 | No | 0.15299 | 0.21712 |

## Locating the effect

| Signed contrast | Estimate | 99% block interval |
|---|---:|---:|
| Error asymmetry without inversion, no extra wait | 0.13444 | [0.11688, 0.15200] |
| **Error asymmetry with inversion, no extra wait** | **−0.12826** | **[−0.15135, −0.10516]** |
| Main effect of stored label, no extra wait | 0.00309 | [−0.00968, 0.01586] |
| Main effect of final target, no extra wait | 0.13135 | [0.11530, 0.14740] |
| Extra delay effect on stored-label contrast | 0.07243 | [0.05527, 0.08958] |
| Extra delay effect on final-target contrast | −0.00863 | [−0.03936, 0.02211] |

The asymmetry without inversion repeated the scale seen in P20. With the last inversion, its sign reversed. The large short-wait difference followed the expected detector target. It remained visible when the two equal input bits were prepared independently without the first CX. The no-inversion asymmetry was 0.12109 on route 0 with independent preparation, 0.12370 on route 0 with copying, and 0.13216 on route 2 after exchanging E and R. The three preregistered controls were 0.96582, 0.93262 and 0.58626 and all passed.

The additional wait also made the stored bit matter. As a scale check after the primary calculation, the calibration snapshot for site 147 gave T₁=412.0 µs. A simple excited-state survival model gives loss 1−exp(−32.768/412.0) ≈ 0.0765, close to the estimated 0.0724 change. State preparation, the final gates, readout, decay during acquisition and other correlated errors can combine. This comparison does not identify a defective part or calibrate a correction to P20. The ordinary output's signed Z change under the E target switch was 0.00271 [−0.01656, 0.02199].

This is a reproducible positive diagnostic for a forward error mechanism. It neither transports the output into a previous event nor proves that any such transport is universally impossible. The [analysis](../reference.py) and [separate raw-bit recount](../../tests/test_ensemble.py) leave the original P20 estimates unchanged.
