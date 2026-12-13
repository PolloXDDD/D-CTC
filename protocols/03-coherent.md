# P03 · Coherent interaction with an unmeasured candidate port

Preregistered for ibm_marrakesh (R,C)=(5,6). This probes a specific conjecture that a coherent unmeasured output of the interaction could re-enter its own input at a physical gate boundary. The circuit issues no instruction that implements such a connection. A state-discrimination test can check one predicted consequence. It cannot identify the physical mechanism on its own.

## Derivation

Take a public basis sign h in {−1,+1} and a balanced binary preparation label j. The only logical input carrying j after the preparation barrier is R in |ψ_j⟩ = Ry(h(2j−1)π/4)|0⟩. Prepare C in an X eigenstate |±⟩ with nuisance seed s in {0,1}, upstream of the hypothesized splice. For the interaction, SWAP R and C. R now coherently controls which rotation acts on C. Implement V₀=Ry(hπ/4) followed by a controlled Ry(π−hπ/2), giving V₁=Ry(π−hπ/4). No mid-circuit measurement, loop-state input computed from j, acceptance condition or classical feedback is used. Never measure C.

If a physical D-CTC replaces the ordinary preparation of C at the interaction boundary, tracing out R gives

    Φ_j(τ) = Σ_i τ_ii V_i |ψ_j⟩⟨ψ_j| V_i†.

The correct branch maps |ψ_j⟩ to |j⟩. The wrong branch returns the wrong label with probability 1/2. The wrong population e must obey e=e/2, hence e=0. Positivity then sets both coherences to zero. The unique fixed point is |j⟩⟨j|. The R output measured in Z would identify j perfectly. This argument assumes a separate pure input per setting, as in the distinguishability proposal of [Brun, Harrington and Wilde](https://doi.org/10.1103/PhysRevLett.102.210402). Applying a nonlinear rule to a larger mixture including preparation labels is a different assumption. See [Bennett et al.](https://doi.org/10.1103/PhysRevLett.103.170502).

With ordinary forward evolution, Z on R reads the populations of the nuisance C, independent of j. Accuracy is 1/2. In X, R retains a phase fringe because ⟨ψ_j|V₀†V₁|ψ_j⟩=h/√2. Thus the signed mean h(−1)^(s+Y) in the X arm is 1/√2 forward and zero for the hypothetical pure return. This second observable checks whether interference survived.

A separate reference omits the SWAP and controlled rotation, applies Ry(hπ/2) to R and reads Z. This is the ideal single-copy minimum-error measurement. For the balanced pure pair with squared overlap 1/2 the Helstrom bound is (1+√(1−1/2))/2 ≈ 0.853553. It holds for a common trace-preserving measurement receiving only one independent input with this overlap. Our preparation and measurement share an IBM controller. An overshoot would first call for testing side information, imperfectly known overlaps and the preparation assumption.

## Analysis plan

Use all j,h,s, with arms 0 (Z), 1 (X), 2 (reference). Run 12 separately shuffled blocks, seed 2026121303, 128 shots per PUB for 36,864 trials. Verify that the compiled suffix after preparation is independent of j for fixed h,s,arm. Each interaction must retain five CZs and exactly one measurement of R. The reference must have no CZ. Report the Z success fraction as primary, X signed fringe, and reference success with two-sided 99% block Student intervals. Flag a primary interval excluding 1/2 or an absolute deviation exceeding 0.05. Control checks require fringe above 0.45 and reference above 0.75. Report any primary lower endpoint above the ideal Helstrom benchmark separately. Do not infer a discovery from any threshold.
