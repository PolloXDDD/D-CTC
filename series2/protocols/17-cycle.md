# P17 · Three local XOR operations and an asymmetric three-party return rule

**Prospective, new hardware.** We investigate whether an interaction with a consistent multi-party causal rule can make its own input consistent without supplying the solution. The interaction uses a three-party function from the classical noncausal-process literature, see [Baumeler and Wolf, examples and Table I](https://arxiv.org/abs/1507.01714). The local XOR choices, comparison of stationary distributions and one-pass physical controls are part of this test. A computation of the wiring rule is distinct from an actual return from its exit. We do not wire the result into a later evaluation, compute and load a fixed state, or simulate a closed process.

## A fixed bit string need not specify a unique Deutsch state

Write strings in A,B,C order. At station i an entering bit yᵢ and local choice xᵢ produce oᵢ=yᵢ XOR xᵢ. The environment sends onward the three-bit word

    g(o) = ((1−o_B)o_C, (1−o_C)o_A, (1−o_A)o_B).

The proposed spontaneous boundary identifies its outgoing carriers with the carriers just before the three local interactions. Both local outputs and the final result are recorded in Z. The carrier map is a classical Markov map on the eight diagonal entries and erases input coherences. Each basis label y goes to g(y XOR x). After one interaction its image is in the set L={000,001,010,100}. The following is an exact truth table of the four remaining columns. It is algebra for a proposed experiment, not measured data.

| x | y=000 | y=001 | y=010 | y=100 | Unique fixed string |
|---|---|---|---|---|---|
| 000 | 000 | 100 | 001 | 010 | 000 |
| 001 | 100 | 000 | 001 | 100 | 100 |
| 010 | 001 | 001 | 000 | 010 | 001 |
| 011 | 001 | 001 | 100 | 000 | 001 |
| 100 | 010 | 100 | 010 | 000 | 010 |
| 101 | 100 | 010 | 000 | 100 | 100 |
| 110 | 010 | 000 | 010 | 001 | 010 |
| 111 | 000 | 010 | 100 | 001 | 000 |

For the six nonconstant x, the directed graph has one recurrent class consisting of one fixed string, g(x). Any stationary density operator is concentrated there. For either constant x, there is also a three-cycle. All mixtures of the stationary point mass at 000 with the uniform distribution on that cycle solve the Deutsch equation. The maximum-entropy choice is uniform over L. It is an extra convention. Testing only the existence of one self-consistent bit string would overlook that distinction.

## A communication benchmark

Use the six nonconstant inputs with equal frequency. Require all three reported y bits to equal g(x). In a definite serial order with an input-independent first station that sees only its own x bit and independent prior resources, no more than four of six assignments can win. For each local bit there are three possible remote pairs, two with target zero and one with target one. A first guess cannot be right on all three. Shared randomness and arbitrary later communication do not improve the bound. It is tight, for example with A first guessing zero, B guessing x_A and C computing its correct component after hearing A and B. The fixed settings are known to a common controller in this experiment, so the bound is a reference. A violation would not by itself be a device-independent causal finding.

If three new unbiased coin outcomes X are generated *inside* the interaction and averaged in the trace over ordinary inputs, X XOR y is uniform for each entering y. The unique stationary carrier distribution is then uniform on L and independent of the realized X. The win rate over all eight values is 1/4, while applying a separate fixed-string rule after learning X would give 1. A branch-by-branch maximum entropy convention instead gives 13/16. The standard forward circuit with equatorial seeds gives 1/8. The averaged Deutsch distribution puts no weight outside L, compared with 1/2 for forward operation. Both the game and the support are observable without selecting trials.

## Physical implementation

Use ibm_kingston on six adjacent sites (3,4,2,1,16,23) in the local order (C_A,M_A,C_B,M_B,C_C,M_C). Site 0 in this local numbering connects to 1,2,4. Sites 2 and 4 connect to 3 and 5. Each M starts in the ground state. Inside each station CX(C,M) followed by CX(M,C) moves the carrier to M and vacates C. Generate a setting on each vacant C and read it into X. For a measured one, physically flip both C and M. This clears C and applies the local XOR. Read all M to O. Use the three measured wires as physical controls for the environment, without using O in classical software. End with a Z read of each C to F.

The environment uses a relative-phase Toffoli with a complemented first control for each AND. Phases drop out of the recorded classical channel. Between ANDs, SWAPs route the carrier and memory wires. The ordered schedule in local site numbers is

    swap(0,2), swap(4,5), AND(not 4,1 → 0) for station B
    swap(0,2), swap(2,3), AND(not 2,4 → 0) for station A
    swap(4,5), swap(0,4), AND(not 1,2 → 0) for station C
    swap(2,3), swap(0,4).

All six wires return to their original physical sites, at a later time. The compiled design must contain 39 CZ gates, three conditional instructions and nine classical reads. The gates after O must be identical for all settings. Bits from low to high are ABC for O, XYZ for measured choices, and DEF for F. A is the low bit of every packed three-bit word. In the written truth table A is the left-hand character.

## Settings and decision

Use 32 circuits per shuffled block, 12 blocks, 128 shots each, total 49,152. Shuffle seed 2026121317. In arm 0 choose all eight x in advance. Cross with both uniform signs of the Y eigenstate on all three upstream carriers. In arm 1 use all eight sign combinations and generate each X by a Hadamard and measurement on the vacated C. In arm 2 prepare the eight Z calibration words on the three upstream carriers and x=000. The calibration words cover all inputs equally and do not depend on the solution.

Reconstruct y from O XOR the assigned setting in arm 0, including recorded setting errors. In arm 1 use O XOR the actual X. Primary score is the arm 0 win rate for the six preassigned nonconstant settings. This stratum is fixed by the program before data collection. Report the equal-input diagnostic and all eight static rates. Report both arms' weight outside L and the within-shot win rate. Keep every shot. No shot is selected by correctness or by measured X. Use two-sided 99% complete-block Student intervals. Flag a primary departure if the interval excludes 1/8 or the absolute difference exceeds 0.05. A repeat would be needed before interpreting a discrepancy. Check the static setting accuracy (>0.9), the fraction F=g(O) over all trials (>0.65), the calibration O word accuracy (>0.75) and the marginal coin frequencies (each within 0.1 of 1/2). Record true circuit data even if any check fails.
