# P01 · Does a late SWAP write predict an early physical read?

Recorded before submission. This is an intervention screen. It cannot establish a spacetime loop. All circuits in this protocol are for physical processors.

## Hypothesis and intervention

Test an extra physical boundary rule. Suppose a register at the output of a SWAP could, without classical iteration, replace its own input immediately before an earlier read. The initial seed is upstream of that hypothetical boundary. A classical record of the read leaves the region. This is an additional, falsifiable conjecture about a device, not something predicted by the mere presence of a SWAP.

Prepare C with a nuisance bit s. Measure it into a classical bit A. After a full barrier write b on L and 1−b on R. Select L if r=0, R if r=1. SWAP the selected source with C. Read C into F and both sources into L′, R′. A is never used as control. Let w=b XOR r, the late value routed to C. No fixed-point solver, feedback of A or shot filtering is used. All three factors s,b,r run in a complete factorial. The unselected neighbor supplies a complementary, pulse-balanced control.

- Forward circuitry with an identical prefix at each s predicts A=s and F=w in the ideal limit. Even with noise confined to the prefix, the marginal distribution of A cannot depend on b,r for fixed s.
- A physical link back from the output of the SWAP to the input just before the read would have reduced channel Φ_w(τ)=|w⟩⟨w| for every τ. It has one fixed point, so the ideal prediction is A=w, F=w for both seeds. The late source is prepared on the ordinary input port only. No loop state is supplied from a computed answer.
- The rival hypothesis is **specific**. IBM's circuit interface provides no documented backward link. The conjectured return is an extra property being tested. A reset inside the proposed link, a different interface, or a different interaction could change the prediction.

## Analysis plan

Use ibm_fez, physical (C,L,R)=(23,22,24). 16 separately shuffled complete blocks of eight circuits, 256 shots per circuit (32,768 shots), fixed shuffle seed 2026121301. Use a single SamplerV2 job, no mitigation, no postselection. If the target is unavailable, document a change before execution.

The primary statistic is the mean of +1 when A=w and −1 otherwise. Its ideal forward value is zero by factorial balance, and its ideal return value is one. Also report the same statistic with A versus s, F versus w, and the selected source after the SWAP versus A, plus unselected source versus 1−w. Require both seed and final-write contrasts above 0.8 to use the ordinary-circuit sensitivity estimate. A genuine large return could itself destroy the seed contrast, so report all results regardless.

Compute a two-sided 99% Student interval using the 16 complete-block contrasts as replicates. It describes between-block scatter under independent, approximately normal block errors. Also give the shot-independent *model assumption* explicitly if using a shot-based interval. Flag |primary| > 0.05 or a 99% block interval excluding zero for follow-up. No early stopping or selection of blocks. These are screening rules, not discovery thresholds. PUB order is a requested order, not proof of chronological execution. Check that the compiled instructions through the first barrier after A are identical at fixed s and that three entangling operations remain for each SWAP.

The controller receives the whole program in advance and returns records together. Compilation, shared control electronics, crosstalk, memory and batch drift remain possible sources of apparent dependence. A later independently generated intervention, external time-stamped commitment of A and independent replication would be needed to attribute direction. This experiment does not perform those operations.
