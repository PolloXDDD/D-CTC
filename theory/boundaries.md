# A fixed point, a return channel and a closed worldline are three different claims

**Scope.** This is a mathematical audit of the tested hypotheses. It assumes ordinary quantum operations to derive the null, then explicitly relaxes the input boundary to derive the competing predictions. It makes no assertion that the additional boundary exists.

## 1. State condition

Let R denote all ordinary input systems and C the proposed returning register. The [Deutsch prescription](https://doi.org/10.1103/PhysRevD.44.3197) uses an initially uncorrelated pair of states ρ and τ. For a given unitary U the conditions are

    Φρ(τ) = Tr_R[ U (ρ ⊗ τ) U† ] = τ
    ρ′    = Tr_C[ U (ρ ⊗ τ) U† ].

Apparatus states, probes and outcome records can be included in R. A nonselective physical measurement with its record retained has a unitary dilation. Tracing out those records gives the corresponding channel on C. Changing what is measured, or conditioning on a particular outcome, can change the channel. A projective probe of the would-be loop is therefore an intervention in the model. [P10](../protocols/10-probe.md) explicitly incorporates the disturbance.

For fixed ρ, Φρ is continuous on the compact convex set of finite-dimensional density operators. A fixed point exists by Brouwer's theorem. This existence argument neither supplies a physical return path nor fixes a choice among multiple fixed points. For example the identity map has every density operator as a fixed point. A maximum-entropy selection would be another assumption. The primary positive-strength tests here either avoid this ambiguity or predict a unique measured population.

There is a second ambiguity. A classical random source included in R is averaged when R is traced out. Applying the prescription independently after observing a classical label instead can change correlations. [P08](../protocols/08-late-coin.md) separates a marginal prediction from that stronger branch-dependent rule. The discrimination benchmark [P03](../protocols/03-coherent.md) states its per-pure-input convention. The entangled source in [P05](../protocols/05-parity.md) explicitly places the purification in R.

## 2. A forward-only null and its assumptions

Let Mₐ be the trace-nonincreasing operation recording an early outcome a. Its output includes any surviving memory. Let Λₓ,ₐ be an arbitrary later trace-preserving process, with the entire environment and adaptive classical control included. If x is an intervention unavailable to the preparation and early instrument, and the record is stable, then

    P(a | do(x)) = Tr[Λₓ,ₐ(Mₐ(ρ))] = Tr[Mₐ(ρ)].

This is an equality of **unconditional** records. It still holds with entanglement, ordinary memory, adaptive future operations and a quantum-controlled order internal to the later region. It can fail as a statistical inference if the earlier state, pulse compilation, retention, or readout depends on x. Postselection introduces a normalization by a success probability. Correlation with a later random bit can also arise because the earlier system affects the bit generator in the usual direction.

A late operation that cannot be represented as a trace-preserving map on this forward history, or a globally imposed boundary that changes the input to Mₐ, escapes the premise. Testing such departures is legitimate. Observing noise in a control is insufficient to establish one. The argument is conditional and does not ban other physical theories.

A stronger obstruction to interpreting a finite data set is information access. If the whole program j is known to an ordinary controller at the outset, **any** finite transcript distribution can be factored as

    P(o₁,…,o_n | j) = ∏_i P(o_i | o₁,…,o_(i−1),j).

A forward sampler with the corresponding tables would reproduce it. This is a counterexample to identification from that interface, not a claim that IBM implements such a table. It is an existence proof and was not run as an experiment. Identical compiled prefixes reduce some simple leakage explanations but do not remove prior program access. [P06](../protocols/06-temporal.md) prevents an ordinary advance copy of the selected public challenge under explicit beacon and timestamp trust assumptions. In return it loses coherent continuity. [P08](../protocols/08-late-coin.md) keeps one shot intact but cannot publicly commit its first bit during that shot.

## 3. Why a partial-return fit would be ambiguous

Consider the extra boundary ansatz used in P06 and P09,

    τλ = (1−λ) σ + λ Φ(τλ),    0 ≤ λ < 1.

For density matrices, trace distance contracts under Φ. The right-hand side is therefore a contraction with constant at most λ. The solution is unique. Repeated substitution gives the identity

    τλ = (1−λ) Σ_{n=0}^∞ λ^n Φⁿ(σ).

The omitted remainder after n terms has trace norm λ^n. A completely ordinary process with a geometrically distributed number N of forward interactions, P(N=n)=(1−λ)λ^n, has exactly the same unconditional state if fresh independent inputs are available each time. N is finite with probability one and has mean λ/(1−λ). No truncation or approximation is needed for this equality of distributions. Consequently the partial-return curve alone cannot distinguish a physical backward coupling from uncontrolled recirculation. This counterexample was derived algebraically, not executed as a substitute for the objective.

In finite dimension the Abel limit λ→1 projects onto the fixed subspace. One way to see this is that a power-bounded channel cannot have a nontrivial Jordan block at an eigenvalue of modulus one. The factor (1−λ)/(1−λμ) vanishes for each eigenvalue μ≠1, and equals one for μ=1. Interior Jordan terms also vanish. The limit may depend on σ when the fixed subspace is large. It need not be a maximum-entropy state. Taking the limit in an equation does not manufacture an infinite physical history.

For the P09 channel Φ(x)=(1−η)x+ηb this yields A=λη/(1−λ+λη). At every nonzero η a full return would give A=1. At every fixed λ<1 the alignment tends to zero as η goes to zero. A finite weak-angle sweep can reject a large effect for those settings. It cannot resolve an arbitrary singularity between them.

## 4. Why one-copy access matters

If the same trace-preserving channel receives only ρ(p)=(1−p)ρ₀+pρ₁, every outcome probability is affine in p. For a trace-decreasing filter with positive success rates at both endpoints, the conditional probability lies between the two endpoint values by the ratio calculation in P05. Thus a strict interior peak in every fixed preparation context is incompatible with either description. This claim requires that a reference system and a classical label be unavailable to the tested operation.

There is an exact ordinary counterexample when two copies are available. If independent ordinary bits B and C both have one-probability p, the XOR B⊕C gives the same 2p(1−p) curve as the proposed parity return. A device which learns p may also prepare that distribution directly. A stronger experiment must certify the number of inputs and limit access to the reference. It must also test the complete input-output relation, not only one nonlinear statistic.

## 5. What a physical success would require

The experimental program tests consequences of particular candidate links. On IBM Quantum, each submitted interaction has an ordinary forward schedule. No API call here has identified a connection from an event to its own past. Neither a calibrated SWAP, a feedforward pulse nor an inverse operation implements that connection by definition.

A credible claim needs mutually supporting evidence. Identify a physical carrier and a return boundary independently of its computational output. Manipulate or sever that path while holding the ordinary channel fixed. Verify the Deutsch marginals and the product assumption across interventions and reference systems, without supplying a solution. Exclude ordinary memory, hidden copies, postselection and source leakage. Replicate across independent laboratories. For a literal spacetime CTC, also establish a future-directed timelike trajectory returning to the same spacetime event with positive local elapsed proper time. A return to the same chip address at a later clock time is insufficient. An operational anomaly without this last evidence would be a discovery to investigate under its own description.
