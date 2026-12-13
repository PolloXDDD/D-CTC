# P14 · Can separated entangled spins serve as a controllable return link?

**Retrospective data analysis.** This plan records the choices before our own numerical reduction. Both data sets and the published Bell summaries already exist. The second run is a separate data set used for evaluation here. This is neither a new laboratory acquisition nor a blind replication by the present investigators.

## Proposed path and a necessary observable

A proposed way to build a loop without a quantum computer is to use measurements on entangled matter at separated stations as two faster-than-light links. Operationally, the receiver must obtain information about a freely chosen distant setting before an ordinary message can arrive. Strong correlations visible only after comparing both notebooks do not supply this capability.

To see the kinematic requirement in one model, place B initially a distance L away, receding from A at speed v. Let signals have controllable speed u>c in each emitter's own inertial frame, with immediate reply and no preferred-frame constraint. A transmits at (0,0), and B receives at t₁=L/(u−v), x₁=u t₁. For the reply let its displacement in the B frame be (T,−uT). Transforming to A, arrival at x=0 requires γT=x₁/(u−v). The A-frame arrival time is

    t₂ = t₁ (2u−v−vu²/c²)/(u−v).

Returning before departure would require v/c > 2(u/c)/(1+(u/c)²). A preferred time ordering or a slow reply changes the proposal. This formula uses spacelike signals and a timelike waiting segment. It would not by itself establish a closed everywhere-timelike worldline. The experiment below looks only for the first resource, a usable single leg, with no claim of performing a moving-frame relay.

## Inputs and reduction

Use the two published Delft electron-spin [run 1](https://doi.org/10.4121/uuid:6e19e9b2-4a2d-40b5-8dd3-a660bf3c0a31) and [run 2](https://doi.org/10.4121/uuid:53644d31-d862-4f9f-9ad2-0b571874b829) data archives. Retrieve the data from 4TU, verify hashes, and read only the comma-separated measurement files. Independently implement the authors' original event-ready windows, invalid-marker rules and spin readout. Preserve the published boundaries. Never scan windows or discard valid events based on settings, clicks or agreement. The repository will hold code and aggregate counts only, with access to the original data at 4TU.

Validate the reduction against the [second article](https://arxiv.org/abs/1603.05705), especially its Table 1, and the [first article](https://doi.org/10.1038/nature15759). Require the four input counts per run to be (53,79,62,51) and (69,69,78,84) and the two game scores to be 196/245 and 237/300 using the herald-dependent winning rule. A mismatch invalidates the interpretation until explained.

## Choice of decoder and test

Use a,b for the settings at A,B and x,y for their binary spin readouts. The known herald H equals one for a same-detector herald and zero for opposite detectors. Align signs using x′=x XOR (a AND H) at A and y′=y at B. This operation uses only local information and the common herald, granted as side information. The comparison game is won when x′ XOR y′ = a AND b. The distant setting is forbidden to the local decoder.

For each direction learn from run 1 only. At each local setting l choose between predicting the local aligned readout z or its complement as the remote setting. Use z if its frequency of one for remote 1 is at least its frequency for remote 0, otherwise use its complement. This maximizes the training balanced accuracy among these two choices. Do not retrain or tune on the second data. Report the resulting ordinary accuracy in both runs.

The two primary checks are one-sided exact conditional tests for unusually high correct counts in run 2, one per direction. Within each local setting, detector period (old or new) and herald sign, fix the margins of predicted and actual remote ones. If the remote bits are exchangeable independently of the local predictions within these strata, the overlap count K has probability

    P(K=k) = binom(G,k) binom(n−G,B−k) / binom(n,B)

for G predicted ones, B remote ones and n total. The correct count there is n−G−B+2K. Convolve integer numerators across strata and divide by the product of denominators. Report the conditional null expectation as well as the raw count. Use a Bonferroni threshold of 0.005 per direction. This assumption can fail with time-dependent choice biases or memory. It is not the model used for a loophole-free Bell test. Also tabulate the raw conditional frequencies by receiver setting. This tests particular one-bit receivers, without bounding every possible communication channel. A reproducible association would require checks for setting leakage, selection, drift and ordinary signals. The use of external archived data fixes the limits of what can be independently verified about timing and laboratory controls.
