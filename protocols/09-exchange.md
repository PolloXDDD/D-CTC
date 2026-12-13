# P09 · Weak exchange, coherent memory and the singular limit

The goal is to discriminate instantaneous self-consistency from a finite exchange. No projective measurement or classical feedback occurs inside the interaction. All measured wires are read only at the end.

## Physical interaction

Use ibm_fez (C,M,L)=(23,24,22). Upstream of the conjectured boundary prepare C in one of the two X eigenstates indexed by s. Copy its Z label coherently to an initially empty memory using CX(C,M). Prepare the source L in a late bit b and implement the excitation exchange

    U(θ) = Rxx(θ) Ryy(θ) = exp[−i θ (XX+YY)/2],   η = sin² θ.

The two generators commute. States 00 and 11 are unchanged. In the one-excitation sector the action is cos(θ)I−i sin(θ)X. This is a physical gate decomposition into native CZs and rotations, not access to a continuously tunable coupler in the laboratory. The primary arm reads M and L in Z and never measures C. The memory label was recorded before the exchange but is not a publicly committed earlier classical outcome.

## An effect that survives arbitrarily weak exchange in the full model

Tracing out M eliminates the off-diagonals in C before exchange. For population x entering the memory interaction,

    Φ_b,η(x) = (1−η)x + ηb.

For each η>0 there is a unique fixed point x=b. At η=0 every diagonal state is fixed and no unique prediction is assigned. The hypothesis is that C after exchange physically returns just before the memory interaction. At nonzero exchange the memory would then contain b, even for tiny η. No fixed state is computed and installed. On a forward device the memory is balanced and independent of b for every angle.

Consider the extra physical ansatz τ=(1−λ)σ+λΦ(τ), where σ is the independently chosen upstream probe. This models partial coupling to a returning boundary. It is a conjecture, and only λ=1 corresponds to a full Deutsch return. With A=2Pr(M=b)−1 this gives

    A(η) = λη / (1−λ+λη),    Q(η)=2Pr(L_out ≠ b)=η[1−A(η)].

The weakening limit η→0 and the full-return limit λ→1 do not commute. A forward process independently using the same source bit on n successive exchanges would instead give 1−(1−η)^n for the final memory alignment if it sampled the state after those exchanges. Finite ordinary relaxation has no nonzero plateau as η tends to zero for fixed n. This distinction motivates testing several angles. There is no such iteration in this experiment.

## Physical controls and decisions

Use θ=kπ/16 with k=0,1,2,4,8. For every k use both s, both b and two arms. Arm 0 reads M,L. Arm 1 reads M,C in X and measures the signed phase correlation J=(−1)^s⟨X_M X_C⟩, predicted cos θ in the forward model. This follows because only the unexchanged component overlaps the source label of the other memory branch. In a separate echo arm (arm 2 at k=4,8), undo the exchange with its inverse before measuring X. Ideal J then recovers to one. Reversing gates is an ordinary chronological operation.

Use 12 complete randomized blocks, seed 2026121309, 48 circuits per block and 80 shots per circuit, total 46,080. The primary statistic is the equal mean of A for the four strictly positive settings. Use two-sided 99% block Student intervals. Flag if the primary interval excludes zero or |mean|>0.05. Report A,Q,J at every angle. Require Q(8)−Q(0)>0.65 and echo J(8)−direct J(8)>0.55. Check five CZs in each direct interaction, nine with the echo, and an identical prefix through the memory tag for each seed. Do not infer a sharp transition from a finite sweep or identify a spacetime loop from a circuit echo.
