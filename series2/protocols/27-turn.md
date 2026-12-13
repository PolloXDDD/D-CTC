# P27 · Repeating a phase contrast and changing the outgoing stationary label

**New prospective physical test.** In [P26](../reports/26-discrimination.md) the early label success was 0.26208, with a 99% block interval containing 0.25. A comparison chosen after inspecting the data gave 0.27490 for seed zero and 0.23730 for seed one. The unadjusted difference of 0.03760 had a 99% paired interval containing zero. We will test that direction on new data and change the gate after recording both candidate bits. No earlier observations enter either test.

## What changes after the early record

Use the same prepared R, blank A, initial P,M, interaction, 12 CZs, final readout and physical sites 57,67,68,69 of ibm_kingston. Retain seeds 0 and 1. These differ by a sign on the high qubit, leaving the Z populations alone. For each label and seed, insert a rotation Rx(θ) on M *after* the controlled basis rotation but before the negative-control carry. Use θ in {0°,60°,90°,120°,180°}. At zero the program must match the archived P26 QASM byte for byte. Check that the other settings have a common prefix and suffix around the added rotation up to barriers. Both earlier records already occupy A,R. They are read at the end and R still controls the carry. We cannot certify a separately available earlier measurement. The pulse choice is present in the submitted circuit.

Write the two saved bits as p,m, the final carrier bits as u,v, and the true label as b,s. The rotation changes the test outcome to the opposite value with probability r=sin²(θ/2) when p=b. When p differs from b the measured qubit is an X eigenstate before Rx, so it remains balanced in Z. The original rule advances by one modulo four if m differs from v. Thus the advance probabilities for the four states, arranged as target, same basis with opposite sign and the two other-basis states, are r, 1−r, 1/2, 1/2.

Equal stationary flow round this directed cycle gives the normalized probabilities

    (1−r, r, 2r(1−r), 2r(1−r)) / (1 + 4r(1−r)).

The same expression covers the endpoints by continuity or by directly identifying the unique absorbing label. These probabilities are predictions only. The processor applies one interaction with no stationary-state initialization.

Define W = mean of I(p=b) times (2I(m=s)−1), L = mean of I(p=b) times (2I(v=s)−1) and B = mean of I(p=b). Use every observation. Under the specified full return W=L=cos θ/(1+sin² θ), B=1/(1+sin² θ). For a forward encounter W=0, L=cos θ/2 and B=1/2. A biased earlier memory could alter W, but a constant offset cancels in the end-to-end contrast.

| θ | W full | W forward | L forward | B full |
|---:|---:|---:|---:|---:|
| 0° | 1 | 0 | 1/2 | 1 |
| 60° | 2/7 | 0 | 1/4 | 4/7 |
| 90° | 0 | 0 | 0 | 1/2 |
| 120° | −2/7 | 0 | −1/4 | 4/7 |
| 180° | −1 | 0 | −1/2 | 1 |

## Fixed sample and decisions

One job with 12 shuffled blocks, seed 2026121327. Each block contains 4 labels × 2 seeds × 8 slots. Slots 0 through 3 repeat the original circuit. Slots 4 through 7 use the four nonzero angles in increasing order. There are 16 shots per instance, 768 instances total and 12,288 shots. The zero angle therefore has 6,144 new trials and every other angle 1,536. Check a minimum remaining balance of 10 seconds on the Open Plan and an 8-second execution limit before submission. Do not resubmit based on observations.

1. At zero angle compute the difference in early complete-label success between seed zero and seed one within each block. The sign chosen in P26 is positive. This tests reproduction of an earlier diagnostic, which on its own would have no direct temporal interpretation.
2. Compute E=(W at 0° − W at 180°)/2 in each block. A full return predicts one and forward operation zero. The secondary interior comparison at 60° and 120° predicts 2/7 and zero respectively for the two models.

Use a one-sided paired Student test over the 12 block values for each primary score, with a positive alternative, Bonferroni threshold 0.005 each. Report two-sided 99% block intervals, all W,L,B values, success rates, and high-bit validity probabilities. Treat the model for block means as an approximation susceptible to temporal dependence. Require the final contrast (L at 0° − L at 180°)/2 above 0.32, absolute L at 90° below 0.12 and valid transition rate above 0.85 at every angle. Failed controls make an anomalous outcome inconclusive. Keep all invalid transitions. No measurement of this kind independently certifies a physical return channel.

[Design](../../dctc/designs.py) · [analysis](../turn.py) · [IBM client](../../dctc/hardware.py).
