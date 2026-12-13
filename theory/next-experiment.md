# The missing experiment · Independent intervention during one coherent run

**Proposal only. No such apparatus was available in the IBM submissions.** The current series does not supply an actual return path. At present there is no verified method here to fabricate one. An experimental test should be usable if a candidate physical link becomes available.

## Why the next step changes the interface

P06 publicly committed the record before an external pulse but crossed a reset. P08 preserved a single shot, yet its operations shared a controller. A decisive continuation would combine stable readout before an independent setting is generated, a live carrier with verified continuity, and independent manipulation of the alleged return path. The accessible Sampler interface accepted complete circuit programs and returned classified records after execution. We did not obtain a live external input and trusted readout port for that interval. Additional repetitions of the same API calls cannot establish those capabilities.

A second obstacle is physical. Propagation around a conventional microwave ring, a SWAP network, delayed feedback or time reversal of a Hamiltonian is still a sequence of events with increasing laboratory time. Such an instrument is useful as a null control. No design in this repository identifies a spacetime segment carrying a quantum system back to a prior event.

## Intervention design

1. Identify a proposed physical carrier, its entrance and exit, and a falsifiable definition of when it is connected. Specify the spacetime event to which it is alleged to return. Instrument an independently controlled interruption of the proposed route and a matched sham with the same ordinary loading. Establish baseline loss, delays, thermal behavior, coupling and reset history. Fix the primary prediction before acquisition.
2. Place an independent, append-only recorder at the early probe. Use a local redundant witness and a signed time base. A server receiving a batch of measurement bits at the end cannot substitute for this recorder. Validate that the probe and candidate remain in the required operating regime. The probe interaction must be included in the consistency equation.
3. After the recorder acknowledges the bit and the uncertainty intervals on time no longer overlap, draw two fresh independent fair bits on an isolated system. The first sets a late write B. The second selects a connected or interrupted path R. Permit no prior stored table of these settings on the apparatus. Match both routes in pulse timing and energy. Require a second logger for the decision and actual intervention.
4. Verify that the upper bound on decision and control latency still fits within the **measured** continuity window, with margin. The absolute clock value alone is insufficient. Check the experimentally supported dwell time, coupling and storage fidelity. Include known forward correlation controls, disconnected trials, a deliberately delayed dummy source and tests for hidden copies, crosstalk and timing leakage. A classical register, a frozen oscillator phase or a reset memory is not evidence of quantum continuity.
5. Preregister the full denominator, failure policy and primary sample size. Retain attempted trials, aborts and clock failures. If the signed record, independence, or timing conditions fail, report the experiment as inconclusive. Do not replace or drop trials based on agreement. Unblind after the fixed sample is locked. Repeat on a second independently designed apparatus.

## A conservative sensitivity calculation

For one early bit A per validly defined trial let Y=(2A−1)(2B−1)(2R−1), with R=1 for connected. The difference between connected and interrupted signed agreement is d=2 E[Y] for a balanced path assignment. Under a forward-only null, conditional on the entire past including A, the two new settings are independent fair signs. The score is a fair sign even if the apparatus has arbitrary memory and the earlier records are badly biased.

For a fixed sample of N trials the one-sided bound is

    P_null(mean Y ≥ h) ≤ exp(−N h²/2).

For the stated alternative assume E[Y | past] ≥ d/2 trial by trial, with the conditioning taken before the relevant independent choices. A sufficient design size for false-positive probability α and miss probability β is

    N ≥ 8 (√ln(1/α) + √ln(1/β))² / d².

This follows by requiring √(2 ln(1/α)/N) + √(2 ln(1/β)/N) ≤ d/2 and using bounded martingale differences. For an expected difference of 0.05, α=10⁻⁵ and β=0.1, 77,162 trials suffice under those assumptions. This is a design calculation, not a claimed sensitivity of P06 or P08. The number of independent choices matters more than the number of bits returned by a single setting.

The score would probe an operational backward influence for the specified intervention. No single threshold would certify a Deutsch CTC. Some closed maps do not signal in a specific experiment. In a positive case, characterize the induced channel with several independent inputs, test the fixed-point residual and joint reference predictions on held-out settings, vary the path delay and strength, and independently verify spacetime closure. Also test alternative causal models with matched ordinary resources. If the effect tracks a preparation label, conditioning rule or hidden copy, attribution to a physical return fails.

## Geometry and theory

For a literal closed timelike worldline in a Lorentzian spacetime with signature (−,+,+,+), require evidence of a future-directed curve γ with γ(0)=γ(1) as spacetime events, g(γ̇,γ̇)<0 along the curve and positive proper time. The same spatial address at two times does not satisfy this definition. An alternative theory would need a comparably operational account of identity, elapsed local time and the causal order that replaces the metric description. It must recover ordinary independent-choice experiments in their tested regimes. Even then, matching Deutsch's quantum prescription is a separate experimental question.
