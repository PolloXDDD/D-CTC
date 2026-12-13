# P27 · The rotation changed the exit. The phase difference did not repeat.

**New physical IBM experiment.** [Kingston job dcfhp28m0k8s738nqq1g](https://quantum.cloud.ibm.com/jobs/dcfhp28m0k8s738nqq1g) supplied 12,288 new shots from 768 circuit instances and used 7 seconds of QPU time. [Prospective protocol](../protocols/27-turn.md) · [archived measurements](../data/p27-kingston/) · [statistics for all 12 blocks](../data/p27-kingston/analysis.json).

## Did the P26 seed dependence repeat?

At zero rotation, 384 circuit instances repeated the earlier program listings exactly, with 16 shots per instance. The original [P26](26-discrimination.md) had 32 shots per instance. The new run used only phase seeds zero and one. It produced 766 successes among 3,072 observations of seed zero, and 776 in 3,072 of seed one. The difference was −0.00326 with a 99% paired block interval of [−0.03962, 0.03311]. The prospective upper-tail p-value was **0.606935**. The earlier +0.03760 difference did not reproduce. The original observation is excluded from the new test.

## Does changing the exit alter the saved input?

Let W be the signed match of the saved low bit to the supplied sign, counting zero when the saved basis is wrong. L substitutes the outgoing low bit in the same score. B is the saved basis success probability. All outcomes contribute, including invalid transitions.

| Rotation | W measured | L measured | B measured | W and L under full return | L forward | Valid increment or stay |
|---:|---:|---:|---:|---:|---:|---:|
| 0° | +0.01156 | +0.45296 | 0.49040 | +1 | +0.5 | 0.95654 |
| 60° | −0.00586 | +0.23503 | 0.47982 | +2/7 | +0.25 | 0.95443 |
| 90° | −0.02930 | −0.01107 | 0.49154 | 0 | 0 | 0.95508 |
| 120° | −0.02148 | −0.23372 | 0.48633 | −2/7 | −0.25 | 0.95508 |
| 180° | +0.01823 | −0.45703 | 0.51562 | −1 | −0.5 | 0.94466 |

The second primary score was (W at 0° − W at 180°)/2. We obtained **−0.00334**, with a 99% paired block interval [−0.02422, 0.01754] and a one-sided p-value of 0.685288. Ordinary evolution predicts zero. The tested autonomous boundary predicts one. The secondary interior contrast at 60° and 120° was +0.00781 [−0.02711, 0.04274], versus 2/7 for the boundary. Neither of the two primary tests reached its threshold of 0.005.

The corresponding late contrast was +0.45500 [0.42542, 0.48458]. This activates the positive control. It also resolves an attenuation relative to the noise-free forward ideal of 0.5, consistent with the observed imperfect transfer and readout. Every prospective control threshold passed. A [second decoder](../../tests/test_turn.py) computed both contrasts as integer sums before scaling and matched all 12 blocks exactly. IBM's second download matched all listings and all classified shots.

The earlier information was stored coherently on two qubits and measured at the end. A single controller knew the angle. These results contradict the ideal stationary prediction for this device and did not show evidence for an earlier response. Establishing a real path would require independent timing and a physically accessible carrier with a separable intervention.
