# P17 · A cyclic response function did not close its own input

**Physical IBM observation.** Job [dcf57mvamn1s73ase03g](https://quantum.cloud.ibm.com/jobs/dcf57mvamn1s73ase03g) on ibm_kingston returned all 49,152 shots over 384 circuit instances. Final charge 16 seconds. The [prepublished plan](../protocols/17-cycle.md) specifies 39 CZ gates, eight routed SWAPs inside that decomposition and three conditional operations. A separate IBM download confirmed the listings and byte records. [Data](../data/p17-kingston/) · [all block estimates](../data/p17-kingston/analysis.json).

| Observable | Measured | 99% block interval | Ordinary ideal | Full return |
|---|---:|---:|---:|---:|
| Three simultaneous wins, six nonconstant settings | 2,406 / 18,432 = 0.13053 | [0.12210, 0.13897] | 0.125 | 1 |
| Wins for constant settings | 787 / 6,144 = 0.12809 | [0.11817, 0.13801] | 0.125 | Any weight on the fixed string |
| Wins for three fresh on-chip choices | 1,528 / 12,288 = 0.12435 | [0.11511, 0.13359] | 0.125 | 0.25 for the averaged map |
| Outside the four possible return words, preassigned settings | 12,031 / 24,576 = 0.48954 | [0.48198, 0.49711] | 0.5 | 0 |
| Outside those words, on-chip choices | 5,964 / 12,288 = 0.48535 | [0.47604, 0.49466] | 0.5 | 0 |

The response F equaled g(O) on 43,943 / 49,152 trials (89.40%). Other controls gave 95.15% correct preassigned settings, 93.64% correct calibration words, and fresh setting one-frequencies 0.5070, 0.5081 and 0.5085. All thresholds passed. The primary statistic stayed near 1/8, below the 2/3 causal benchmark under local input isolation. The actual device shares a controller. The data do not certify isolation.

## A secondary departure requiring a control

Both outside rates are a little below 1/2, with pointwise 99% intervals excluding 1/2. This was not the primary decision and many diagnostics were examined. Neither departure approaches the prediction of zero. To locate its origin, write the three reconstructed incoming bits as signs zᵢ=2yᵢ−1. The majority indicator is exactly

    1{weight(y) ≥ 2} = 1/2 + (z_A + z_B + z_C − z_A z_B z_C)/4 .

The measured one-frequencies were (0.48999, 0.49540, 0.49227) in the static arm and (0.47860, 0.49870, 0.48958) in the fresh arm. The triple-sign averages were −0.00285 and −0.00765 respectively. Thus small single-bit offsets account for most of the discrepancy. This identity locates the statistic, without identifying the mechanism. A stored excitation could decay during the measurement and conditional operations. That would favor logical zero in this coding. A return should instead be sensitive to which words the **last** transformation can emit. A prospective change of storage coding, delay and the final output tests these explanations separately.
