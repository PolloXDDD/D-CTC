# P26 · A counter with a unique stationary label and a one-copy bound

**New physical IBM experiment.** [Job dcfhmi0m0k8s738nqnkg](https://quantum.cloud.ibm.com/jobs/dcfhmi0m0k8s738nqnkg) on ibm_kingston completed 12,288 shots in 384 circuit instances. The charge was 6 seconds of QPU time. A second download verified all 384 programs and the complete ordered bit record. [Protocol](../protocols/26-discrimination.md) · [all measurements](../data/p26-kingston/) · [analysis and blocks](../data/p26-kingston/analysis.json).

The experiment presented one of four nonorthogonal states to a two-bit counter. The counter advances if its low bit disagrees with a quantum measurement in the basis specified by its high bit. For each fixed input, only the state with the correct complete label has zero probability of advancing. Its stationary probability has to be one under the proposed boundary. We let the physical interaction act once on a pair of X eigenstates. No label was loaded into the counter. The input record and the final register were measured together at the end.

## First result

| Main score | Counts | Estimate | 99% block interval | Ideal forward | Full specified return |
|---|---:|---:|---:|---:|---:|
| Correct input label | 2,147 / 8,192 | 0.26208 | [0.24825, 0.27592] | 0.25 | 1 |
| Correct exit label | 3,562 / 8,192 | 0.43481 | [0.41950, 0.45013] | 0.4375 | 1 |
| Exit minus input | +1,415 / 8,192 | +0.17273 | [0.16395, 0.18150] | +0.1875 | 0 |
| Valid high-bit rule | 7,824 / 8,192 | 0.95508 | [0.94967, 0.96049] | 1 | 1 |
| Reference label | 2,019 / 4,096 | 0.49292 | [0.48724, 0.49860] | 0.5 | 0.5 |

The input label is the registered primary endpoint. Its interval contains 0.25. It is well below the ideal limit of 0.50 for a single quantum input with a fixed instrument, even allowing device-side filtering. The reference arm uses an independently selected measurement basis. Its small shortfall from 0.50 is consistent with imperfect hardware. The main basis contrast was 0.46826 and the reference matched-basis contrast 0.49268. All specified control thresholds passed. The 99% intervals use 16 complete blocks as the units. They do not cover systematic uncertainty.

## Secondary findings retained for follow-up

Input counts by true label (rows) and measured label (columns) were as follows. The expected forward count in every cell is 512.

| True label | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| 00 | 551 | 490 | 513 | 494 |
| 01 | 519 | 525 | 484 | 520 |
| 10 | 512 | 507 | 538 | 491 |
| 11 | 526 | 466 | 523 | 533 |

All four diagonal counts are above 512. The sum fails the prospective test for departure. The output success probabilities by label were 0.37598, 0.49707, 0.37549 and 0.49072. They follow the ordinary distinction between predecessor states with advance probability one half and one. Of the 8,192 transitions, 3,964 stayed at their label and 3,860 advanced. A further 185 jumped by two and 183 by three modulo four. All 368 invalid transitions are retained. These imperfections help explain why ideal secondary transition rates should not be expected exactly. A shift in a genuine physical mechanism cannot be extracted by silently removing these rows.

The early scores by upstream phase seed were 0.27490, 0.23730, 0.26514 and 0.27100. The largest contrast, seed zero minus seed one, was **+0.03760**. Its unadjusted 99% paired block interval was [−0.00655, +0.08174]. This pair was chosen after examining four scores. A new sample should test the specific sign contrast and vary the outgoing low bit after both initial records are stored. Such a variation should change the earlier winner under the proposed boundary, while a simple bias that follows the preparation would stay put.

The controller can read each input's preparation program. The four observations per shot are delivered by the same sampler. The test supplies neither a certified hidden input nor a separate clock for the early record. No time-reversed route was identified. [Independent bit decoder](../../tests/test_discrimination.py).
