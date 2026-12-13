# Testing a physical Deutsch closed timelike curve

[En español](README.es.md) · [Spanish report with figures](output/pdf/informe-dctc.pdf) · [Hardware ledger](results/all-jobs.csv) · [Reproduce the measurements](REPRODUCING.md)

**As of 13 December 2026, we have not demonstrated a physical D-CTC or a signal returning to an earlier event.** We completed 23 IBM Quantum jobs, tested two classical systems and reanalyzed published measurements from other laboratories. We found reproducible effects of storage, readout and temporal reflection. None established the missing physical transport path.

In Deutsch's model an ordinary input ρ interacts with a putative returning state τ. The product-state prescription requires

    τ = Tr_R [ U (ρ ⊗ τ) U† ].

A successful device would have to impose this boundary autonomously. A fitted fixed point cannot establish physical return. Our [assumption audit and counterexamples](theory/boundaries.md) include an exact forward construction giving the same reduced state as a proposed partial-return model.

## A physical test with different predictions at the two ends

We inverted the final three-bit output of a six-qubit network. If the output distribution returned to the entrance and both records were faithful, the change should have appeared in both. We measured final shifts of **+88.23 and +87.51 percentage points** and earlier shifts of **−0.41 and −0.35 points**. Both earlier 99% intervals include zero.

![Earlier and final effects of inverting the last three bits. The earlier intervals cover zero. The final shifts approach 88 percentage points. The axes use different scales.](reports/inversion-en.png)

Changing the storage coding during a controlled wait did affect the recorded earlier labels. The magnitude is consistent with an excitation-loss mechanism. [Protocol](series2/protocols/18-inversion.md) · [results and sensitivity to record errors](series2/reports/18-inversion.md).

## Physical hardware archive

| Processor | Completed jobs | Circuit instances | Shots | QPU seconds |
|---|---:|---:|---:|---:|
| ibm_kingston | 10 | 5,248 | 441,088 | 151 |
| ibm_fez | 9 | 3,904 | 315,136 | 107 |
| ibm_marrakesh | 4 | 2,064 | 189,696 | 65 |
| **Total** | **23** | **11,216** | **945,920** | **323** |

The [complete ledger](results/all-jobs.csv) links the prospective protocols, public push timestamps, job IDs, final QPU charges, and SHA-256 digests of the bit files. Circuit instances include repeated settings. We retained every classified shot. No simulator, external fixed-point solver or success filter supplied a measurement. We fetched the program listings and bit data from IBM again using the same account. These are provider consistency checks. An independent replication would require new apparatus or investigators. The [first P20 submission](series2/data/p20-kingston/failure.json) failed at program packing and returned no shots. It is tracked separately from these totals.

## Experiments and limitations

| Question | Finding |
|---|---|
| Could a later value predict a public record? | [P06](reports/06-temporal.md) published its first bits 105 seconds before the signed external challenge. Earlier matches were 50.12%. Later writes were 98.03% correct. The two jobs were separated by reinitialization. [P08](reports/08-late-coin.md) kept a single shot under a shared controller. |
| Can a nonlinear response, teleportation or weak exchange identify a path? | [P05](reports/05-parity.md), [P07](reports/07-teleport.md) and [P09](reports/09-exchange.md) separate the roles of hidden copies, classical records and selection. The selected P09 excursion did not reproduce in [P11](reports/11-repeat.md). [First-series synthesis](reports/synthesis.md). |
| Does physical continuity suffice without quantum hardware? | [P12](series2/reports/12-memory.md) retained a live virtual memory mapping over 32 signed challenges. Early agreement was 49.61% in selected locations versus 50.85% in controls. The physical cells could have changed. |
| Did interrupting the original return route change the early data? | [P22](series2/reports/22-packets.md) used 2,048 live messages and two separate, future sources for the operation and the route. Agreement was 25.90% on the original route versus 24.71% on the alternate route, one-sided p=0.273. Kernel identity is the only continuity established. |
| Do probes agree at entrance and exit? | [P13](series2/reports/13-split.md) resolved a mismatch with two symmetric probes. [P17](series2/reports/17-cycle.md) tested a three-party rule and motivated the [P18 intervention](series2/reports/18-inversion.md). |
| Does applying the boundary to each pure preparation preserve correlations? | [P20](series2/reports/20-ensemble.md) found no resolved gap between two ensembles. A large reference error on one device was reproduced and traced mainly to the final expected label in [P21](series2/reports/21-reference.md). |
| Does a phase-reversed exchange generate single-copy harmonics? | [P23](series2/reports/23-harmonic.md) measured −0.0164 [−0.0664, 0.0336] for the third sine coefficient. The specified boundary predicts −0.25. The [derivation](series2/protocols/23-harmonic.md) includes an inequality for conditional acceptance on one copy. |
| What do other experiments establish? | We reanalyzed data on [entangled spins](series2/reports/14-spins.md), [a ring laser](series2/reports/15-rotation.md), [a quantum SWITCH](series2/reports/16-switch.md) and [a classical time mirror](series2/reports/19-mirror.md). The time mirror reversed the order of two peaks. Both reflected peaks arrived later on the same port. |

## The remaining physical question

A decisive test needs a separately verifiable carrier and route, an independent sealed early record, an external late intervention and the ability to sever that route with matched controls. The Sampler interface used here accepts full programs and returns batch data. We could not combine those capabilities or identify a physical return path. The negative findings constrain the tested hypotheses. They do not establish a prohibition on all future theories.

- [Next experiment and sample-size calculation](theory/next-experiment.md)
- [Time mirrors, fast light and proposed geometric shortcuts](theory/practical-links.md)
- [Scientific sources and related work](theory/sources.md)
- [Hardware data dictionary](results/README.md) and [second-series data](series2/data/README.md)
