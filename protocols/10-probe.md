# P10 · A driven dissipative register with a variable-strength probe

A projective read might destroy coherence relevant to a proposed link. This experiment uses a tunable coherent meter and includes its back-action in the equations. Unlike a SWAP with a prepared late state, the predicted fixed state here is generically mixed and is neither a prepared input nor the environment state. The probe-strength question is informed by [Bishop, Costa and Ralph (2025)](https://doi.org/10.1088/1361-6382/ada90b).

## Candidate channel

Use (C,M,D)=(148,147,149) on ibm_marrakesh. Prepare C upstream of a conjectured return in either Y eigenstate. The meter M and drain D are fresh ground states. In arm 0, the probe precedes the driven channel and C remains unmeasured at the output. To measure a component n=X or Z, rotate that component to Z, conditionally rotate the meter by +α for 0 and −α for 1, then undo the change of basis on C. Read the meter in X at the end.

For entering Bloch vector r, the pointer expectation is sin(α) r_n. The meter states have overlap d=cos(α), so tracing it out contracts transverse components by d and leaves r_n unchanged. Call this action D_n. Next apply a controlled Ry(2π/3) to the drain and CX(D,C). The reduced map on C has survival g=1/4. Finish with Ry(hπ/2) on C for h=±1. The C output is

    Φ(r) = R_y(hπ/2)[ diag(√g,√g,g) D_n r + (0,0,1−g) ].

Its linear part has norm at most √g=1/2. There is a unique fixed point. For the X probe the fixed equations are x=h(g d z+1−g), z=−h√g x. For the Z probe they are x=h(g z+1−g), z=−h√g d x. In each case y=0. The full return predictions are therefore

    X probe, E[h(−1)^M] =  (1−g) sin α / (1+g^(3/2) cos α)
    Z probe, E[ (−1)^M] = −√g cos α (1−g) sin α / (1+g^(3/2) cos α).

These correspond to different channels at finite strength. Combining their components into a single density matrix would be unjustified. The full-return state is not calculated on the device. The candidate law would have to replace the Y probe input autonomously at the boundary. Ordinary trace-preserving evolution after the meter leaves both expectations zero, since either starting Y eigenstate has zero X and Z.

## Order controls

In arm 1 move the same meter after damping and rotation. The ordinary X expectation with sign h is now (1−g) sin α. In arm 2 put the X meter back before the drive but read C in X too. In this arm only, V means the C result instead of the drain. The final signed X response is nominally 0.75. This verifies the later physical rotation in trials containing an early meter. If the final projective read were included inside a return boundary, it would erase the Z component and change the predicted X fixed point to h(1−g). Arm 2 therefore has its own interpretation. A submitted gate listing cannot certify that a particular unused operation was physically emitted in arm 0.

## Acquisition and decision

Use both Y seeds and both signs at α=kπ/12 with k=1,3,6. Arms 0,1 use both axes, arm 2 only X. There are 60 settings in each of 12 shuffled blocks, seed 2026121310, 80 shots per setting for 57,600. Require five CZs, the intended output ports, retained rotation and the same submitted prefix through the drain at fixed seed, strength and pre-drive probe.

The primary score is the mean signed arm 0 X response at k=1,3 only. Forward predicts 0 and full return predicts 0.330232. Use two-sided 99% block Student intervals and flag an interval excluding zero or |score|>0.05. Report each axis, strength and order and the arm 2 final response. Require arm 1 X at k=6 above 0.55, at k=1 above 0.08, and mean signed C in arm 2 above 0.55. Check the mean drain frequency against its nominal forward value of 0.375. No selection, correction of outcomes or feedback is used. This samples finite strengths only. It does not take the limit of an infinitely weak measurement.
