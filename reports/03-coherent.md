# P03 · Phase coherence survived, discrimination stayed near chance

**Physical observation.** IBM Quantum job [dcf0pbtorb1c738ugfu0](https://quantum.cloud.ibm.com/jobs/dcf0pbtorb1c738ugfu0) on ibm_marrakesh. Returned all 36,864 trials, 12,288 per arm. Reported usage 13 seconds. [Protocol](../protocols/03-coherent.md) · [raw shots](../results/p03-marrakesh/shots.jsonl) · [analysis](../results/p03-marrakesh/analysis.json).

| Observable | Observed | 99% block interval | Ideal forward | Ideal pure return |
|---|---:|---:|---:|---:|
| Z identification accuracy | 0.495687 | [0.482876, 0.508498] | 0.5 | 1 |
| Signed X fringe | 0.672363 | [0.657316, 0.687411] | 0.707107 | 0 |
| Reference accuracy | 0.851237 | [0.842189, 0.860285] | 0.853553 | Reference omits interaction |

Both controls pass. The Z score does not trigger the screen. The reference is consistent with the nominal single-copy optimum. The X fringe is substantial, though attenuated versus the ideal forward circuit. A fringe alone is not an entanglement certificate. The two observables conflict with the hypothesized pure-label solution. An ordinary interaction, with a noisy channel acting on the probe, remains a sufficient qualitative account. The third arm shows that the inputs themselves were distinguishable above chance.

The firmware had access to the program. This is neither a device-independent state-discrimination bound nor an experiment with externally certified state preparation. No result establishes an actual return path. Recompute with `python -m dctc.analyze results/p03-marrakesh`.
