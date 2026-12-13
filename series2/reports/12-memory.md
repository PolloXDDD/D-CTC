# P12 · Delayed writes to one live classical mapping

**New experiment without quantum hardware.** A single process retained the original anonymous mapping for 1,063.30 seconds from allocation to readback. It wrote to the same virtual positions with no restart or reinitialization. Retention and readback passed. We did not identify the underlying physical cells. No autonomous return appeared in either planned test.

## External order on 13 December 2026

| UTC | Observation |
|---|---|
| 07:50:02 | GitHub received the [protocol and acquisition program](https://github.com/PolloXDDD/D-CTC/commit/c7fc994e0b96b9c635fe15a3aa6415b21909ace9). |
| 07:50:05.681 | The early read completed according to the process clock. |
| 07:50:13 | [GitHub push](https://github.com/PolloXDDD/D-CTC/commit/f14d01fab580879e7e2d84dfaa383f0c84ae0dd2) committed all 8,192 bytes and timing observations. |
| 07:52:00 | First eligible [drand round 6723910](https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce/public/6723910) scheduled, 107 s after the push. |
| 08:07:30 | Last preassigned round 6723941 scheduled. |
| 08:07:48.954 | All 32 signatures and chain links verified. The process began writing. |
| 08:07:48.955 | The final bit record was complete. |

The publication times are archived service observations. The pulse times are the scheduled releases and do not assert a network receipt at that exact instant. The software clock is not a trusted hardware timestamp. The [early](../data/p12-first/early.json) and [late](../data/p12-first/late.json) byte records, [publication reference](../data/p12-first/push.json) and [pulse sequence](../data/p12-first/pulses.json) are public.

## Planned results

| Quantity | Observed |
|---|---:|
| Early one bits from the timing comparisons | 2,009 / 8,192 |
| Pairs differing at the early read | 1,445 / 4,096 |
| Bytes retained unchanged before the write | 8,192 / 8,192 |
| New values recovered at the selected positions | 4,096 / 4,096 |
| Untouched bytes preserved | 4,096 / 4,096 |
| Prior selected-position matches | 2,032 / 4,096 = 49.609% |
| Prior untouched-position matches | 2,083 / 4,096 = 50.854% |
| Difference D | −0.012451 |
| Conditional null standard deviation of D | 0.009281 |
| Two-sided exact p for D | 0.188379 |
| Two-sided exact p for the selected matches | 0.628125 |

The [locked analysis](../protocols/12-memory.md) counted all 4,096 pairs and conditioned on the biased early record. The 2,651 equal pairs each contribute exactly zero to D. The maximum possible absolute difference given these data is 1,445/4,096 ≈ 0.3528. The separate absolute test of the selected matches covers a case where both locations predict the payload. Neither probability crossed 0.005. The direction was opposite to the suggested positive transfer. No significant reverse effect was detected either.

**Additional robustness check.** If a whole round's payload signs can be jointly reversed independently of the other rounds under the null, allow arbitrary dependence inside a round and condition on the 32 score magnitudes. The same integer sign convolution as P06 gives 867,849,920 / 4,294,967,296 = 0.202062 for a two-sided discrepancy at least 51. This was done after acquisition. It does not prove the randomness or independence of the public service.

**Limit.** This rules against a consistently readable full overwrite of the committed bits under the specified address rule. It cannot rule out a different physical link, an effect restricted to short delays, or a mechanism requiring continuous occupation of a specific material degree of freedom. Classical software cannot verify that kind of occupation on this host. These were actual timed reads and writes with no quantum processing, simulated time loop or externally supplied fixed point.

[All scores](../data/p12-first/analysis.json) · [program](../memory.py). Verify the complete signed sequence offline with `python -m series2.memory verify`.
