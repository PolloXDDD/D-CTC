# P04 · The deficit persists with a fixed SWAP

**Physical follow-up.** [Job dcf0qmnamn1s73as6qkg](https://quantum.cloud.ibm.com/jobs/dcf0qmnamn1s73as6qkg), ibm_kingston, all 36,864 shots, 13 seconds reported. [Protocol](../protocols/04-loss.md) · [records and calibrations](../results/p04-kingston/) · [analysis](../results/p04-kingston/analysis.json).

| Intervention | Source B at p=1 | Old seed O at s=1 |
|---|---:|---:|
| No exchange | 0.86393 | 0.98069 |
| Fixed | 0.84418 | 0.96094 |
| Dynamic | 0.84353 | 0.95573 |
| Extra delay then fixed | 0.77843 | 0.89214 |

The dynamic source population reproduces the P02 endpoint (0.84342) within the precision of both jobs. Dynamic minus fixed is −0.00065 [−0.02444, 0.02314]. The 99% interval does not resolve an extra loss specifically from branching. Fixed minus open is −0.01975 [−0.03746, −0.00204], a change involving both transport and measured port.

The delayed-minus-fixed source difference is −0.06576 [−0.08412, −0.04739]. For the old seed it is −0.06879 [−0.08296, −0.05463]. The early endpoint difference in the dynamic arm is 0.00130 [−0.00631, 0.00892].

**Post hoc scale check.** The pre-submission device snapshot gives dt=4 ns. An additional 4096 dt is 16.384 μs. For each occupied wire, multiply its measured fixed-arm population by exp(−16.384 μs/T₁)−1, using the calibration of the wire *before* exchange. This gives −0.05076 and −0.05661 on sources 38 and 50 (average −0.05368) and −0.06595 on seed 49. Both aggregate estimates are within the observed intervals. This elementary decay law ignores thermal excitation, state preparation, assignment and time-varying T₁. The scale is consistent with ordinary relaxation. It does not isolate the cause of the undelayed deficit. The extra delay was an experimental intervention and does not estimate actual branch latency.
