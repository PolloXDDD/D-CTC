# P18 · Does the majority follow storage loss or the last operation?

**Prospective follow-up to [P17](../reports/17-cycle.md).** Although the primary win rate was ordinary, both secondary outside frequencies fell slightly below one half. This experiment crosses two interventions inside the memory with a disjoint change of the final output support. No fixed word is selected or supplied.

## Predictions

Use the same physical network and the same labels O, X and F as [P17](17-cycle.md), always with the three fresh choices made inside the circuit. Define y=O XOR X. Write m(w)=1 if the word contains at least two ones, zero otherwise. Add these settings independently.

- **Final inversion r.** After all three logical gates and all routing, flip the three output qubits for r=1 and leave them alone for r=0. Then measure F. The nominal output is g(O) XOR (r,r,r). Every possible g(O) contains at most one 1. Its complement contains at least two. Thus m(F)=r for a perfect transfer, regardless of settings, address bias or which fixed point is chosen.
- **Storage code c.** For c=1, invert all three memory wires immediately after transfer from the carriers and again just before reading O. For c=0, omit both inversions. The intervening controlled bit flips commute with this temporary coding in the ideal circuit. The logical map is identical. Thermal loss during storage now pushes the decoded bits toward one rather than zero.
- **Delay d.** For d=1 add 8,192 device clock ticks to all six wires after the first coding operation and before the random bits are generated. For d=0 omit the added wait. The pulses act during a real experiment. This is not a software sleep.

For ideal autonomous closure the incoming distribution must equal the outgoing one. With the specified local operation and faithful measurements, E[m(y)]=E[m(F)] for each r. The primary contrast B=E[m(y)|r=1]−E[m(y)|r=0] must equal 1. This conclusion does not assume the remote choices are fair and holds for either averaging convention in P17. Ordinary trace-preserving evolution after the early records predicts B=0 even if those records have a substantial bias, provided compiler and controller do not leak the setting. With noise, compare B to the corresponding measured contrast on F. This comparison is meaningful only to the extent that y faithfully represents the incoming label. In particular, storage errors are a possible violation of that assumption.

## Detecting storage relaxation

A simple independent ground-state decay model, starting at half occupation, gives pᵢ=exp(−t/T₁ᵢ)/2 for uncomplemented physical memory. Perfect decoding of complemented storage gives 1−pᵢ. The probability of a majority of ones with independent bits is p₀p₁+p₀p₂+p₁p₂−2p₀p₁p₂. Hence the code effect should be more positive after a longer wait. Let D_d=E[m(y)|c=1,d]−E[m(y)|c=0,d]. Report D₀, D₁ and the interaction D₁−D₀. Require a positive lower limit for the latter at 99% on each processor as evidence of a reproducible code-by-delay effect. Report the full four means and all component frequencies. This is a directional check. Finite temperature, measurement and reset errors, timing overheads and correlated noise may affect its size. A positive interaction need not explain every bit of the original offset.

## Execution

Use ibm_kingston at (3,4,2,1,16,23) and ibm_marrakesh at (109,110,108,107,118,129), in P17 site order. Use all eight upstream Y sign patterns and all eight (c,d,r) combinations. Per device use 12 complete shuffled blocks of 64 circuits and 64 shots each, 49,152 shots per device. Shuffle seeds 2026121318 and 2026121358. Keep all trials. Check 39 CZ gates, three conditional operations, nine readouts, the precise delays, the same compiled environmental gates, an unchanged prefix up to the inversion and the correct terminal flips.

Use two-sided 99% Student intervals across complete blocks. Flag departure of B from forward operation if its interval excludes zero or its absolute estimate exceeds 0.05. Report each device separately, with no pooling. Require response F=g(O) XOR (r,r,r) on more than 60% of trials, a late majority contrast above 0.60 and all three random bit one-frequencies within 0.1 of half. Preserve failed controls. Declare no actual causal link without separate evidence of the return path.
