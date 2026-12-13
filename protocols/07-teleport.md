# P07 · Teleportation with a lossy return port

This is a different mechanism from P06. All operations fit inside a single circuit with no cross-job identification. We test the conjecture that coherent exchange of an excitation with a drain could close the receiver's history through a teleportation resource. A true return would have to act in addition to the ordinary forward feedforward explicitly present here.

## Derivation

Use (C,M,I,D)=(50,49,38,51) on ibm_kingston. Let s be the initial probe bit on C. The proposed return enters just before a Z read of C into A. Prepare M in |+⟩ and apply CX(M,C). This makes the resource (I⊗X^A)|Φ⁺⟩ on M,C. Only after the read and creation of the resource prepare input I. Measure I,M in the Bell basis using CX(I,M), H(I) and Z readouts U,V. Apply the physical X correction to C when V=1 and Z when U=1. No bit is sent into the past by software.

Given A=a, the corrected receiver is X^a|ψ⟩ up to global phase. Its one-population is p for a=0 and 1−p for a=1, where p is the input one-population. Couple C to a fresh ground-state drain D using controlled Ry(θ) followed by CX(D,C). This isometry maps |10⟩ to √g|10⟩+√(1−g)|01⟩ and leaves |00⟩ fixed, with g=cos²(θ/2). Measure the populations F,D without rejection. The population map and stationary solution are

    f(x) = g[p + (1−2p)x]
    x* = gp / [1−g(1−2p)].

Here x is the entering probability of A=1. The projective read makes the update classical in the populations. The slope magnitude is at most 1/2, so both tested maps have unique stationary populations. The full dephased state is fixed by that population. The candidate physical return would require the same x* at the first read regardless of s. For Z inputs with p=0 or p=1, the contrast in A is g/(1+g), giving 1/3 or 1/5. The ordinary circuit predicts A=s and no such contrast. At p=1/2, x*=g/2.

In the limit of a lossless NOT (p=1,g=1), a pure classical self-consistent bit is impossible, yet the dephased 50/50 mixture is fixed. At the lossless identity endpoint the population would be nonunique. We avoid this ambiguity by using two strictly lossy interactions. Neither the candidate populations nor the predicted solutions are used as prepared states.

## Arms and analysis fixed in advance

- Arm 0 uses both seeds, Z inputs 0 and 1, and X inputs + and −. Use θ=π/2 or 2π/3, indexed by loss 1 or 2. Report ΔA for each g (Z input 1 minus Z input 0, balanced over s). Primary T is the equal average of the two ΔA values, predicted to be 4/15 for the ideal return and zero forward. Also report early X-input populations and the signed agreement of A with s.
- In arm 0 with Z inputs, the ideal excitation after correction is e=s XOR b. Check the unconditional success fraction for F XOR D=e. Within the two intended e=1 preparations per loss level report the means of F and D as a loss check. This grouping uses settings only. F at loss 1 should exceed F at loss 2 by more than 0.1.
- Arms 1 and 2 omit the drain interaction and use seed zero and all six Pauli eigenstates (basis 0,1,2 for Z,X,Y). Arm 1 applies both corrections. Arm 2 omits them. Record ordinary label success in both. For arm 2 also account for the Pauli frame on every shot by XOR with V for Z, U for X and U XOR V for Y. The raw and decoded scores illustrate how a later record can change inferred information without changing a physical past record.
- Use 12 complete shuffled blocks, seed 2026121307, 28 settings, 128 shots per setting, total 43,008. Require exactly the planned number of branches, five CZs in the damped path and two in the controls. Use two-sided 99% block Student intervals. Flag |T|>0.05 or a primary interval excluding zero. Target excitation parity above 0.8, corrected and frame-decoded success above 0.75, and uncorrected raw success within 0.1 of 0.5. Preserve every shot.

These six-state controls are operational checks with a shared controller. They do not by themselves certify nonclassical teleportation or an isolated receiver. The nonselective transfer and the conjectured backward link have different signatures. A working forward transfer cannot establish the backward link.
