# P23 · Can a phase-reversed exchange generate a third harmonic of one input?

**Prospective single-copy test on ibm_fez.** The target is an autonomous return of the carrier after an excitation exchange with phase +i or −i. Changing the sign of the interaction reverses the ordinary seed signal. The full boundary predicts a third harmonic with the **same** sign in both directions. This contrasts with the entangled source in [P05](../../protocols/05-parity.md), the two mixed preparations of [P20](20-ensemble.md), and the population alignment in [P09](../../protocols/09-exchange.md).

## Physical interaction and predictions

Use ordinary input R with Bloch vector (sin θ,0,cos θ) from Ry(θ) on the ground state. Use θ=kπ/4 for k=0 through 7. Seed C upstream with a Y eigenstate of sign s=±1 independent of angle. C is not measured. There is no classical conditioning. Let h=±1.

    U_h = Rxx(−hπ/2) Ryy(−hπ/2)
        = (S^h ⊗ S^h) CZ SWAP,       S = diag(1,i).

Both forms leave 00 and 11 unchanged and exchange 01 with 10 with amplitude ih. The U_h gate is decomposed into native entangling gates. We have no command that independently connects its output to the past. The boundary hypothesis is that C at exit replaces C at entry without a calculated input. Write x=sin θ, z=cos θ, and let t be the incoming Bloch vector of C. After SWAP the controlled phase damps each local transverse component by the partner's Z expectation. The local rotations then give

    C_out = (0, h t_z x, z)
    R_out = (−h z t_y, h z t_x, t_z).

Under the Deutsch product boundary applied to each fixed input, t_z=z determines t=(0,hzx,z) uniquely. The resulting ordinary output is

    X_out = −x z² = −(sin θ + sin 3θ)/4,      Z_out = z.

For the upstream seed alone, X_out=−h s z and Z_out=0. The equal average over h and s is zero. The prepared seeds are distinct from the predicted fixed states at every angle. No one loads the predicted state, feeds outputs forward to a second use or discards outcomes.

Write m_k for the signed X outcome averaged over h and s at angle k. Use the primary score H₃=Σ m_k sin(3kπ/4)/4. Any common trace-preserving linear operation with one copy of R and independent ancillas gives a constant plus first harmonics, hence H₃=0 by exact discrete orthogonality. The autonomous boundary predicts H₃=−1/4. Also record the Z cosine coefficient (0 versus 1), X first sine coefficient (0 versus −1/4), and the four H₃ values without averaging over signs. A preparation-dependent source error or a controller that learns k can evade this bound. Two or more copies change the allowed harmonic order.

## A stronger diagnostic against single-copy selection

Suppose a fixed trace-decreasing acceptance operation is allowed on the single copy, with independent nuisance labels pooled *before* normalization. For positive success weights the conditional expectation is

    m(θ) = (a+b sin θ+c cos θ)/(d+e sin θ+f cos θ),    d>0.

Let Mₓ=max(|m₂|,|m₆|), M_z=max(|m₀|,|m₄|). Opposite inputs have total acceptance 2d, so subtraction of the unnormalized numerators gives |b|≤d Mₓ and |c|≤d M_z. Next subtract at k=1 and 5. If −m₁ and m₅ are both at least L, the numerator at 5 minus the numerator at 1 is at least 2dL. Its absolute value is √2|b+c|. Thus

    min(−m₁,m₅) ≤ (Mₓ+M_z)/√2.

The ideal closure gives left side 1/(2√2) and right side zero. We use all shots, with no selection. Calculate the observed margin and a simultaneous lower limit by bounding the six individual m values with two-sided Bonferroni Student intervals of level 1−0.01/6. Take the lowest allowed left side and the highest allowed right side. A positive lower margin would require further tests against label-dependent acceptance, nonlinear preparation errors and access to additional copies. A third harmonic alone would not exclude filtering.

## Acquisition and decisions

On ibm_fez use sites R=144 and C=143. Use eight complete shuffled blocks of 96 circuits each, 48 shots per circuit, 36,864 shots total. Shuffle seed 2026121323. Each angle and sign pair has arm 0 for X, arm 1 for Z, arm 2 for an inverse exchange followed by X. The echo uses U_h then its inverse, an ordinary reversible control. Check identical preparations, the compiled interaction for each h, exactly four CZ gates for a direct exchange and eight for the echo, and the named sole detector. Verify at least 22 seconds of Open Plan quota before submitting. Use a 22-second client limit.

Require the mean signed control −2⟨hs cos θ X⟩ above 0.70, echo first sine above 0.65, and absolute echo third sine below 0.10. A full return would itself suppress the signed seed control. All results will be reported. Flag the direct H₃ if its absolute estimate exceeds 0.05 or its two-sided 99% block Student interval excludes zero. Report inclusion of −0.25 separately. Keep the other harmonics descriptive. An apparent effect requires independent replication and a physical path test.

[Hardware implementation](../../dctc/designs.py) · [locked analysis](../harmonic.py).
