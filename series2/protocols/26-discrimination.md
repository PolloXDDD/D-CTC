# P26 · One physical encounter with four nonorthogonal labels

**Prospective QPU experiment.** Could a single interaction in a two-bit cyclic counter physically enforce the distributional consistency of its outgoing and incoming qubits? Test a specific extra boundary at the same pair of sites during one coherent program. The interaction and the initial input run on a real processor. No ordinary iteration occurs. The proposed physical identification across time is an unverified hypothesis. In particular no hardware instruction has been identified that would impose it.

The [Brun, Harrington and Wilde discrimination argument](https://doi.org/10.1103/PhysRevLett.102.210402) motivated the choice of task. The following implementation uses a basis test and an increment on mismatch. Its data include the reported input and the final value, an independently limited single-copy readout and four different upstream phases.

## Prediction without loading a solution

Supply one qubit R in the state ψ(b,s) = Ry(bπ/2)|s⟩ for each bit pair b,s. The four states are two mutually unbiased bases. A blank qubit A begins in |0⟩. The two prospective return qubits P,M have independent upstream X eigenstates with all four sign choices, irrespective of b and s. None of these is the hypothesized computational-basis solution.

1. Save the original high bit p into A by CX(P,A). SWAP M with R, so that R records the original low bit m. Together the records A,R label the incoming counter j=2p+m. Neither record is read by the classical controller during the encounter.
2. Apply controlled Ry(−π/2) from P to M. In the basis of the final Z readout, the resulting low bit v equals s if p=b and is balanced if p differs from b. Toggle P precisely for m=1,v=0. The resulting high bit u=p XOR (m AND (1−v)). This is a relative-phase Toffoli with one negative control. A remote controlled X uses four nearest-neighbor controlled X gates and restores its intermediate qubit. Relative phases do not change these Z probabilities. Read A,R,P,M at the end, keeping **all four bits**. The proposed carrier leaves at P,M, on the original sites.
3. The result 2u+v is j if m=v, otherwise j+1 mod 4. Tracing out the orthogonal A,R records eliminates interference between distinct incoming counter labels. Reading the outgoing P,M without selecting results removes their coherences. Include this measurement in the proposed channel, with the boundary immediately after that dephasing and before the initial record interaction.

For fixed b,s let t=2b+s. The chance to advance from j is zero for j=t, one for its same-basis opposite, and one half for the two other-basis labels. Stationary probability flow π(j) times its chance to advance must be the same on all four edges. It vanishes at t, hence on every edge. This leaves π(t)=1 as the unique solution. The autonomous Deutsch boundary for that preparation predicts perfect identification at A,R. The hardware code does not supply this value, compute the cycle to convergence or send the measured answer through a later repetition.

In ordinary forward operation the A,R label is initially uniform, with success 1/4. The outgoing success is the 1/4 already at t plus the 1/4 at its predecessor times that predecessor’s probability of advancing. This gives 3/8 for s=0 and 1/2 for s=1, averaging 7/16. Averaging over an inaccessible label **inside** the boundary before requiring consistency changes the prediction. In that case every j advances with probability 1/2 and the uniform stationary state gives no information about the label. The primary hypothesis fixes each preparation separately.

## A filter cannot supply the proposed score from this ensemble alone

Write ρ_j=|ψ_j⟩⟨ψ_j| and consider any fixed ordinary device whose only information about the uniformly chosen label is one such qubit. Ordinary ancillas, memories independent of the choice, adaptive measurements and any acceptance rule determined by the device can be absorbed into positive effects E_j for accepted guesses. Let M=Σ E_j and assume nonzero acceptance. Because Σρ_j=2I and ρ_j≤I,

    conditional success = Σ Tr(E_j ρ_j) / Σ Tr(M ρ_j) ≤ Tr M / (2 Tr M) = 1/2.

This includes full acceptance. The proof does not apply to a source label leaking into the controller, higher-dimensional preparation errors or extra copies. The runtime knows the circuit and repeats each setting. This experiment tests the physical implementation with a fixed compiled interaction. It cannot certify the absence of information elsewhere. The label success alone cannot establish a physical return.

## One acquisition and decisions

Use the active IBM Open Plan on ibm_kingston. The ordered A,P,M,R sites are 57,67,68,69. They form a calibrated chain. Fix a client execution limit of 10 seconds and check at least 14 seconds remaining before submission. Use 16 independently shuffled complete blocks, seed 2026121326, with 32 shots per circuit. The 16 main settings per block span every label and phase pair. The eight references use each label and the two fixed measurement bases. The reference encodes the chosen basis on A, rotates R back for basis one and measures it, without any two-qubit interaction. Preparing each state is identical between treatment and its corresponding controls. Confirm the compiled 12 CZ interactions for every main circuit and zero for every reference, a common main suffix after preparation and A,R,P,M bit order. Total 384 circuit instances, 12,288 shots. Classify all trials with no mitigation, postselection or resubmission based on outcomes.

Primary S is the mean of the block A,R success frequencies in the main arm. Give the two-sided 99% Student interval over the 16 complete blocks. Flag departures from forward operation if the interval excludes 1/4 or the difference exceeds 0.04. Check the 1/2 single-copy bound and the ideal value one separately. Record per-label and per-seed frequencies, the late and early difference, and the advance probability. Require three physical control functions.

* The valid high-bit rule frequency must exceed 0.85.
* The mean of I(p=b) times (2I(v=s)−1) must exceed 0.30. Its ideal forward value is 0.5.
* The reference label success must lie strictly between 0.40 and 0.55, and the mean of I(reference basis=b) times (2I(reference sign=s)−1) must exceed 0.36. Both ideal reference values are 0.5.

A failed control makes the physical comparison inconclusive. Preserve every record. A positive effect would require trials with a genuinely hidden, fresh input, controlled path interruption, a check of all induced marginals and independent temporal evidence.

[Source](../../dctc/designs.py) · [compilation and acquisition](../../dctc/hardware.py) · [analysis](../discrimination.py).
