# P05 · A parity test with an entangled source

Locked before either device run. P05r is an independent device repeat using the same analysis, with distinct calibration and shuffled order. It shares the experimenters, compiler, vendor and control platform.

## What the proposed physical law would change

Let E,R be a reference and input, and C the candidate returning memory. Prepare

    |ψ(p,h)⟩_ER = √(1−p)|00⟩ + h√p |11⟩,    h ∈ {−1,+1}.

Isolate E from the interaction. This gives the single input R an actual diagonal marginal without choosing between pure labels by software. Use a fixed two-gate interaction, CX(C,R) followed by CX(R,C). On classical labels its permutation is

    (R=b, C=c) → (Y=b XOR c, C′=b).

Let C′ enter C at the boundary immediately after preparation if a spontaneous physical return exists. No programmed connection, repetition or calculated state is loaded on C. C is left unmeasured. E and Y are measured in Z. The seed for C, an upstream nuisance, is a Y eigenstate chosen independently of p. Both signs of that seed are used.

**Derivation.** Trace out E first. The b sectors are now incoherent. Within either sector the two c values give orthogonal Y, so tracing out Y removes the off-diagonals in the input τ. Therefore Φ_p(τ)=diag(1−p,p) for every density operator τ. This proves uniqueness without solving for or preparing any processor state. The Deutsch product assumption makes b and the returning c independent draws with the same one-probability p, giving

    m(p) = Pr(Y=1) = 2p(1−p).

Ordinary unitary evolution with either Y seed gives m(p)=1/2 for all p. A second, Z-seeded arm tests the permutation, for which ordinary Y=E XOR seed. It shares all gates after the barrier. In a separate source check at p=1/2, measure the E,R correlations in ZZ and XX without the interaction, reversing the sign of XX for h=−1. For trusted Pauli measurements on the same source, (⟨ZZ⟩+h⟨XX⟩)/2 is a lower bound on the corresponding Bell fidelity, from the union bound on commuting stabilizer failures. Values above 1/2 witness entanglement under those assumptions.

## Distinguishing single-copy filtering

For any fixed trace-nonincreasing accepted operation on one diagonal input and a p-independent environment, the conditional probability is

    m_acc(p) = [(1−p)a₀+p a₁] / [(1−p)z₀+p z₁].

Here z_i is acceptance on endpoint i, and a_i is joint acceptance and Y=1. For positive endpoint acceptance this is a convex combination of endpoint conditional probabilities. It cannot exceed both. The usual maximally entangled postselection rule for this permutation gives an effective Kraus operator Tr_C(U)/2 = |0⟩(⟨0|+⟨1|)/2, which gives m=0. We never perform this projection or discard shots.

If the apparatus learns p, accesses E coherently, has additional copies or has setting-dependent losses outside the fixed map, this argument does not apply. For example two ordinary independent copies followed by XOR give exactly 2p(1−p). Firmware knows the angle. This is a discriminating test within a specified model class, not a sufficient certificate of a physical loop.

## Acquisition and decisions

- P05 runs on ibm_fez with (R,E,C)=(23,22,24). P05r runs on ibm_kingston with (105,117,106). Use seeds 2026121305 and 2026121355 for ordering.
- Each has 12 complete blocks with 96 shots per PUB. Within each block use k=0,…,4 for p=k/4, h=±1, seeds s=0,1 and arms 0 (Y seeds) and 1 (Z seeds). Add four source controls at k=2, s=0 for both h and arms 2 (ZZ), 3 (XX). Total 50,688 shots per device. Require the same compiled analysis suffix for all parity settings, three CZs including source preparation, and no C measurement.
- Primary statistic for arm 0 is H=m(1/2)−[m(0)+m(1)]/2, with equal weights over signs and seeds. Predict 0 for the forward model and 1/2 for ideal return. Use 99% complete-block Student intervals; flag an interval excluding zero or |H|>0.05. The two device results will be reported separately.
- For the stronger filtering check, calculate each of the two midpoint-minus-endpoint contrasts separately for every (h,s) in arm 0. Require all eight lower endpoints above zero using two-sided 99.875% block intervals (Bonferroni family bound of 1% per device). An average of opposing monotone curves is insufficient.
- Report Z-arm permutation success (target >0.9), Bell fidelity lower bound (target >0.5) and E population change over the endpoints in arm 0 (target >0.9). Report all data even when checks fail. Use no shot rejection, conditioning on E, mitigation, emulation or fitting of the loop population.
