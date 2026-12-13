# P14 · A usable signal did not follow from the joint Bell correlations

**Reanalysis of external experiments.** B. Hensen and colleagues performed the electron-spin experiments, separated by approximately 1.3 km. We retrieved both measurement archives, used their original event-ready definitions, and tested whether a receiver could infer the distant input from its local data. The [analysis plan](../protocols/14-spins.md) distinguishes this communication question from a Bell test. These are not new IBM shots.

## Validation against the published records

| Delft data | Candidate rows in public files | Original event-ready trials | Counts for 00, 01, 10, 11 | Joint game wins |
|---|---:|---:|---|---:|
| First experiment | 4,746 | 245 | 53, 79, 62, 51 | 196 |
| Second experiment | 1,047 + 2,871 | 56 + 244 | 69, 69, 78, 84 | 237 |

The original data files contain candidates with two-photon signatures. Only the specified heralding windows, valid preparation and invalid-marker rules define the published trials. Neither the settings nor the eventual agreement determine acceptance. Every resulting trial is counted. These totals agree with [the authors’ analysis](https://arxiv.org/abs/1603.05705). The two notebooks jointly give 433 wins in 545 trials (79.45%). Comparing the two notebooks after data collection is an ordinary communication step.

## Can one station read a distant bit?

A receiver uses its own setting and spin outcome and is even granted the common herald sign. For each receiver setting, a rule trained on the first experiment either copies or inverts the aligned local spin outcome. Its choice is frozen for the second experiment.

| Intended transmission | Training correct | Test correct | Conditional null mean | Exact upper-tail p |
|---|---:|---:|---:|---:|
| A to B | 127 / 245 | 148 / 300 (49.33%) | 150.68 | 0.66635 |
| B to A | 130 / 245 | 151 / 300 (50.33%) | 150.75 | 0.53459 |

The probabilities condition on each receiver setting, herald sign, detector period, and the observed prediction and distant input margins. Exchangeability within each group is a statistical assumption. Neither direction passed the 0.005 criterion. The second experiment was publicly available in advance. This is a retrospective holdout check, with limited power for small effects. It does not establish zero signaling for every apparatus, decoder or physical theory. It does show concretely why the joint Bell score is not a demonstrated information channel for the proposed return relay.

## Sources and replay

- [Hensen et al., Nature 526 (2015)](https://doi.org/10.1038/nature15759) and [first 4TU archive](https://doi.org/10.4121/uuid:6e19e9b2-4a2d-40b5-8dd3-a660bf3c0a31).
- [Hensen et al., Scientific Reports 6 (2016)](https://doi.org/10.1038/srep30289) and [second 4TU archive](https://doi.org/10.4121/uuid:53644d31-d862-4f9f-9ad2-0b571874b829).
- [Original reduction code for this reanalysis](../spins.py) · [aggregate counts](../data/p14-spins/aggregate.json) · [decoder tables and conditional tests](../data/p14-spins/analysis.json).

Run `python -m series2.spins` for a fully offline check. Use `python -m series2.spins --download` to download and verify the two original archives directly from 4TU, then recompute their aggregate counts and compare all results. This second check was run successfully. The files are hashed before decoding. No executable from the data archives is invoked.
