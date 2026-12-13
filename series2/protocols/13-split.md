# P13 · Two physical output ports and one boundary, in all three Pauli bases

**Locked before acquisition.** The first series changed the strength or direction of an early probe. Different probes can produce different self-consistency equations. This experiment fixes the entire interaction and varies only how two emitted qubits are read after that interaction. A candidate carrier C never undergoes a direct read in the primary arm. No calculated returning state is supplied. This tests a conjecture of spontaneous closure on a shared physical wire between symmetric excitation exchanges. Each exchange has a standard forward implementation. We know of no mechanism forcing a backward connection.

## A necessary condition independent of the intervening drive

Let V act on a qubit C and a fresh ground-state probe P by

    |0,0⟩ → |0,0⟩
    |1,0⟩ → (|1,0⟩ + |0,1⟩)/√2 .

Apply controlled Ry(π/2) from C to P, then CX(P,C). By linearity, even with a reference entangled with C, the two outgoing marginals are identical. Each is the amplitude-damping channel

    D(x,y,z) = (x/√2, y/√2, (1+z)/2)

on Bloch vectors, with ground state at z=+1. The two outputs in general are correlated and neither is a copy of the input. The first V emits E. After a drive on C the second V emits F. Denote the carrier just before the first V by r and just after the second by t. Then E=D(r) and F=t. An autonomous return from that exit to the proposed entrance requires r=t. Equivalently with these ideal probes,

    R = E − D(F) = 0.

This necessary condition applies to **any** intervening evolution confined to the carrier and fresh auxiliaries if E is isolated and both probes are calibrated. It does not require specifying which fixed point is chosen, knowing the input before the boundary, or trusting the drive angle. The post-interaction bases X,Y,Z on E and F leave the same marginal map on C, provided no readout leaks back into that interaction. No conditioning on probe outcomes is used.

## Drive and competing predictions

Use the ordinary initial states |s⟩ with s=0,1 prepared upstream of the proposed entrance. Between the two V apply Ry(hπ/2) then Rz(π/2) with h=±1. The composite map is

    t = (−y/2, h(1+z)/(2√2), 1/2 − h x/(2√2)).

Its linear part has operator norm 1/2. The unique fixed Bloch vector and emitted states if closure occurs are

    t* = F* = (−h√2/5, 2h√2/5, 3/5),    E* = (−h/5, 2h/5, 4/5).

The squared length of t* is 19/25. This state is mixed and is not provided by any preparation gate. In forward operation E=(0,0,1−s), F=(0,h(1−s)/√2,1/2). The primary statistic is the balanced average over (h,s)

    W = mean[ h (E_y − F_y/√2) + E_z − (1+F_z)/2 ].

Full closure predicts zero. Ordinary ideal operation predicts −1/2. For each setting the coefficient of r−t in this witness has length √3/2. With exact probes the mean trace distance between entrance and exit is thus at least |W|/√3 by Cauchy-Schwarz. If the four relevant expectation estimates have absolute systematic error at most ε each relative to the probe equations, the conservative lower bound becomes max(0, |W|−(2.5+1/√2)ε)/√3. This is conditional, not a device-independent estimate. Report the largest per-component error budget before the bound vanishes, using the end of the 99% interval closest to zero.

## Physical protocol

Use ibm_kingston on (C,E,F)=(105,106,117), then repeat on ibm_fez at (23,24,22). Use shuffled seeds 2026121313 and 2026121353. Each run has 12 randomized complete blocks of 60 settings, 80 shots each, 57,600 shots. Archive both runs regardless of outcome. Register bits are U (low) and V (high). Bases a=0,1,2 are X,Y,Z. Measure both outputs in the same basis in any given circuit.

- Arm 0 measures E,F after both exchanges. Use each s, h and a. Compute W and all E,F components separately by s,h. Changing a must preserve the full compiled prefix through both exchanges.
- Arm 1 measures C,F after the same interaction. Use the same 12 settings. This independently checks the symmetry of the second exchange on the states of interest. The direct read of C makes it a distinct control.
- Arms 2 and 3 test the isolated first and second exchanges respectively. Prepare each of the six signed Pauli eigenstates on C. Code s=0,1 for ±Z, 2,3 for ±X and 4,5 for ±Y. Set h=0 and measure C and the activated probe in the three bases. Test each marginal against D. For the excited input the nominal shared state is the Bell state Ψ+. Its fidelity under trusted Pauli measurements is (1+XX+YY−ZZ)/4.

Require six CZ gates for the paired exchanges, three for each single exchange, exactly two measurements and the stated output ports. Use the same wire and calibration throughout each run. Check that both isolated Bell fidelities exceed 0.8, that the largest absolute error of any isolated single-qubit component mean from D is below 0.15, that the largest mean discrepancy between C and F per setting in arm 1 is below 0.15, and that the arm 1 signed F_y drop from s=0 to s=1 exceeds 0.4. These are equipment checks, not calibrated worst-case error guarantees.

## Decisions

Use a two-sided 99% Student interval over the 12 complete-block W scores on each device. Flag a departure worth investigating if the interval excludes the forward value or the estimate differs from −0.5 by more than 0.05. State separately whether the interval excludes the ideal closure value. The two devices are reported separately and no results are pooled. Retain every shot. Do not repair W by postselection or error mitigation. Assess the remaining X,Y,Z residuals and gate checks descriptively. A zero residual alone cannot identify closure. Ordinary state preparation, environmental relaxation or a badly depolarizing probe can also erase the discrepancy.
