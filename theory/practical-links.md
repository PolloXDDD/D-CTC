# Can an accessible component supply the return segment?

**Feasibility analysis, 13 December 2026.** The laboratory data below come from the cited investigators. Our new contribution here is to apply the same decision rule to several different proposed paths. Most can be tested without a quantum computer. We know of no demonstrated laboratory return segment meeting this criterion.

## One clock and a new choice

Equipping a device with two clocks that disagree can make an ordinary transmission appear to have negative duration. Use a single recorder for departure and return. Build in a late intervention with a bit that was unavailable to the early recorder. Before the bit is generated, publish the early record or have an independent observer seal it. Keep every attempt, including silence. Check the complete distribution of that record under the two settings, with independently varied connected and severed paths.

A useful **kinematic** target is a cycle whose end can occur early enough to affect its own start. A useful **physical** target is a separately identifiable transport mechanism. A useful **statistical** target is a setting-sensitive signal on the connected path absent from the sham. Success on the third would motivate much closer inspection of the first two. Failure on the third has power only for alternatives predicting a readable response. Some stationary boundary conditions erase the dependence on this bit.

## 1. A time mirror, two time mirrors, or many

The [four P19 oscilloscope records](../series2/reports/19-mirror.md) show a real way to reverse the order of features. In a simple uniform medium with a switch at time s, take the entry time u ≤ s. The reflected feature reaches the original port at r=s+b(s−u), for a positive speed ratio b. The slope is negative while the wait is positive. A striking proposal is to chain two such elements with different ratios to produce a net time translation.

For the second mirror, the first output must reach the new device by the second switch time s₂. Put v=r₁(u)+d with transport delay d≥0. Then

    r₂(v)−u = (1+b₁)(s₁−u) + d + (1+b₂)(s₂−v) ≥ 0.

The same argument adds a nonnegative term for each later mirror. Algebraically one can fit an affine composition that extrapolates to negative waits outside the domain. At an extrapolated point at least one mirror would have had to reflect a feature which had yet to enter. The hardware assumption that would have to change is explicit. Any new link must be calibrated **on valid inputs**, including unpredictable perturbations. The oscilloscope records show averaged forms and contain no such late interventions.

## 2. Fast light, anomalous dispersion and negative atomic times

[Wang, Kuzmich and Dogariu](https://doi.org/10.1038/35018520) report a group index of −310 ± 5 in a gain-assisted caesium vapour cell. The peak appeared to leave before entering. [Stenner, Gauthier and Neifeld](https://doi.org/10.1038/nature02016) tested the time needed to **detect information** in a fast-light medium. In that experiment it took slightly longer than in vacuum. [Angulo and colleagues](https://arxiv.org/abs/2409.03680) report an integrated weak probe of excitation conditioned on transmission, including a value of (−0.82 ± 0.31) times a positive reference. The statistic is a conditional phase integral. None of these numbers by itself is a signed message arrival time.

A causal linear time-invariant device has the response

    y(t) = ∫₀^∞ h(a) x(t−a) da + n(t).

Make two candidate inputs identical before a randomly chosen modification at t₀. At every t<t₀ the signal terms agree exactly, even when group delay is negative. If the pre-existing noise and internal state have the same distribution, so do the records available then. This proof concerns causal support. It does not assume a particular slope for the phase. In a driven nonlinear circuit the analogue is the independence of the earlier output from the future intervention, conditional on the entire history. Observing a response before the intervention after excluding correlations would falsify that premise.

**Testable variation.** Use the same smooth leading edge, then choose a phase bit with an isolated source. Compare the unconditioned records on the two routes with a causal detector whose decision deadline is frozen before the settings exist. Include termination, blank input and equal-gain bypass controls. A zero-phase offline filter can mix future samples into past estimates. It must stay out of the early decision. A hidden earlier choice, pre-ringing from a waveform generator, clock skew or excluding undetected events would defeat the test. We did not have access to such a modulator or a single-trial record of this experiment.

## 3. Teleportation, a traversable throat and clock offsets

[Jafferis and colleagues](https://doi.org/10.1038/s41586-022-05424-3) used nine physical qubits and 164 two-qubit gates to study a sparsified many-body Hamiltonian and a teleportation protocol. [Kobrin, Schuster and Yao](https://arxiv.org/abs/2302.07897) dispute how far the fitted Hamiltonian generalizes. Even granting an accurate description of the target dynamics, the laboratory still needs a route to an earlier event. [Gao, Jafferis and Wall](https://arxiv.org/abs/1608.05687) explicitly distinguish traversability from a violation of causality in their coupled-boundary construction. Our [P07](../protocols/07-teleport.md) tests an ordinary forward communication channel. It supplies no independent gravitational throat.

Consider the stronger [Morris, Thorne and Yurtsever](https://doi.org/10.1103/PhysRevLett.61.1446) scenario. Suppose two physical mouths can be maintained, with a real transport offset Δ compared to the common exterior frame. Suppose a timelike carrier enters at A, emerges at B a coordinate duration τw−Δ later, and returns externally over length L at speed v<c with control delay d. In a stationary flat exterior the same-clock test becomes

    T_A = τw + L/v + d − Δ.

A negative result for T_A would allow waiting at A to complete the ideal path. Zero requires a complete timelike trajectory, including the joins. At L=1 m the external light-travel lower bound alone is about 3.34 ns. Actual transport and control cost more. This inequality is a **necessary budget for that design**, with all terms in one exterior time convention. A programmed clock offset never appears in T_A. Moving an ordinary clock changes elapsed proper time without creating an additional transport path.

A proposed throat would need a stress-energy source, stability, causal orientation, independent probes of passage, control of backreaction and consistency with precision measurements. [Ford and Roman](https://arxiv.org/abs/gr-qc/9510071) obtain stringent constraints for static wormholes using quantum energy inequalities with specified fields and scale assumptions. Those assumptions are relevant to that construction. They do not prove that all possible dynamics forbid all loops. No hardware or data examined here supply a traversable, time-shifted throat or a mechanism selecting a Deutsch state.

## 4. A falsifiable departure and its cost

An alternative field law could have a small response to the future, for example an advanced term κ q(t+T) at an isolated readout of a controlled source q. In a closed experiment q could itself depend on the readout. For the diagnostic, interrupt this dependence, use random signs q, randomize the candidate path and measure the signed contrast at one independently chosen lag T. Specify geometry, allowed bandwidth, a stable boundary prescription and a predicted lower bound on |κ| before measurement. A fit of an unrestricted lag kernel after looking at a trace has very little evidentiary value.

A restricted statistical form is P(A=B | connected)=(1+κ)/2 versus 1/2 when interrupted, for reliable binary recovery. For fair fresh challenges a forward apparatus cannot obtain the excess even if its early signs are biased or have arbitrary memory. The [finite-sample design](next-experiment.md) gives the required number of independent challenges. An actual theory would also have to explain the null results of conventional experiments, account for energy and information, and explain what fixes the correlations when the loop is closed. This hypothetical term is a prediction template. No physical source for it has been established. A successful test would still leave the [Deutsch boundary question](boundaries.md) open.
