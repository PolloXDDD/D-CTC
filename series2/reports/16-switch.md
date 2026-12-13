# P16 · Reproducing an optical quantum SWITCH and locating its causal boundary

**External experimental data.** T. Strömberg, P. Schiansky, R. W. Peterson, M. T. Quintino and P. Walther performed the [Sagnac quantum SWITCH experiment](https://arxiv.org/abs/2211.12540). Their [Zenodo archive](https://doi.org/10.5281/zenodo.8171117) is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We did not operate this interferometer. We independently read the two detector tables, summed the two polarization columns per port and retained the original trigger and dark columns in aggregated form. Our [derived table](../data/p16-switch/ports.csv) contains 312 rows, with 52 promised operation pairs in each of six acquisitions. The archived coincidence entries are already floating point values, not an unprocessed sequence of photon arrival times.

## A reason to try this route

A single photon can traverse two devices in a coherent superposition of opposite spatial directions. The final path degree of freedom distinguishes UV+VU from UV−VU. With one use of each unknown operation, this can exceed the authors' causal-separability benchmark for discriminating commuting and anticommuting pairs. The benchmark depends on the black-box promise and resource count. It is not an unrestricted causal inequality.

This makes a quantum SWITCH an interesting candidate if superposing orders could also return a message to the source. A direct diagnostic would require an upstream record fixed before a separately chosen late setting and a physical path returning to that event. The archive contains integrated, heralded coincidences at the exits. It lacks that earlier retained register. Interference in the outgoing photon's path can alter the final detector statistics even when the preparation precedes the whole device and detection follows it.

## Reanalysis and discrepancy

For each pair let c and a be the sums over polarizations of the archived com and acom ports, divided by the common number of triggers. The identity calibration identifies the com field as bright for commuting pairs. We use the authors' Eq. (60) rule for the class, namely i=0, j=0 or i=j. The other promised pairs anticommute. We independently check the complete list with the three-dimensional axes of Eq. (59). Let s be a positive relative efficiency multiplier. For commuting pairs the success fraction is sc/(sc+a), and for anticommuting pairs it is a/(sc+a). Use all settings with equal weights.

| Reduction | Mean success | Smallest single run/pair |
|---|---:|---:|
| No added relative scaling | 0.99371379 | 0.97494616 |
| One example slope magnitude 2.3095 for all runs | 0.99638457 | 0.98899551 |
| A separate efficiency regression per run | 0.99639074 | 0.98945089 |
| Article, rounded | 0.99639 | 0.9895 |

The first fixed-slope calculation got close to the mean and missed the minimum. The supplement's Fig. 6 describes fitting a straight line to the two port efficiencies. Applying one such fit to each of the six acquisitions, with s equal to the negative slope of a against c, gives the last reanalysis row. This change was made after inspecting the disagreement. It is a reproducibility check, not a preregistered discovery test. The fitted multipliers range from 2.28336 to 2.41031. The largest is in H0, which also has the smallest observed probability, at operation pair (9,0). The largest individual result, 0.99996837, rounds to the published 0.99997. Taking the minimum only after averaging the six runs per pair would instead give 0.99035813. We can recover the rounded published summaries without establishing that every internal processing step was identical.

Subtracting the dark columns once more from these floating point fields produces 23 ratios outside [0,1]. That diagnostic is preserved. We did not truncate the ratios or use that subtraction in the reported result. We refer to the two files as H and P because the archive README repeats one input description while its example labels the second set differently.

## What the evidence establishes

The apparatus distinguished operation pairs with high success among recorded coincidences. A numerical success probability exceeding the quoted 0.904 causal-separability benchmark does not certify a closed timelike trajectory. The two paths can encounter the operations in different orders while advancing in laboratory time. No absolute probability of receiving a signal before preparation is estimable from these integrated counts. An interferometer that routes a photon back to the same beam splitter at a later time would not meet the requested physical condition.

[Analysis](../data/p16-switch/analysis.json) · [reduction](../optics.py). Run `python -m series2.optics` with the standard library. For the source check install h5py and run `python -m series2.optics --download`. The source archive is verified by SHA-256 before any table is opened. Only numeric HDF5 arrays and column labels are read, with no execution of the bundled script or object deserialization. Both modes were run.
