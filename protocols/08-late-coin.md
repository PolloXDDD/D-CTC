# P08 · Delayed random choice with a switched source

The externally committed P06 challenge required separate jobs. Here there is one shot-level execution and a physical controller choice after the first read. It trades public temporal commitment for continuous operation. The intervention is part of the input channel. The marginal Deutsch condition need not imply that an individual future outcome was predicted.

## Protocol

Use ibm_marrakesh, (C,L,B,U)=(5,6,34,148). These random-bit sources have no gate with the receiver. The minimum coupling-graph distance of B and U to the pair is 10 and 28 edges, respectively, in the inspected eligible edge list. They still share control electronics. Prepare C upstream in either Y eigenstate, read A in Z, and only then prepare B with one-probability p=k/4 for k=1,2,3 and U with one-probability 1/2. Measure both bits. Use a conditional physical X on L to write

    w = (B if connected else U) XOR mask.

Exchange C with L. Record the receiver F and vacated L. No selection of an outcome, rejection, retry or bit conditioning is allowed. The cut disconnects B from the write without removing the random generator, the conditional gate or the SWAP. The mask and cut are known in advance to the compiler. Check that through measurement of B and U, the submitted sequence is identical at fixed seed and p.

## Different predictions for mixed inputs

Test a candidate splice from the output of the exchange to the input of the first read on C. If the random source is part of the ordinary input, trace it out when computing the Deutsch channel. This is a replacement channel with population q=P(w=1). The unique marginal is diag(1−q,q). The incoming candidate is independent of the ordinary source register in the Deutsch product state. With no physical path from A to B, the early record need not match the realized B in a particular shot, even with the proposed link.

A stronger alternative treats each late branch as its own boundary, so A=w for each shot. It changes joint correlations. It is a distinct hypothesis, not a consequence of the averaged Deutsch equation. Standard forward behavior gives a balanced A for either probe and no such influence.

For X equal to A or F define Δ(X) as the change in mean X XOR mask from p=1/4 to 3/4 in the connected arm, minus the same change with the cut. At p=1/2 define K(X) as signed agreement of X with B XOR mask, connected minus cut. Signed agreement is twice the match fraction minus one.

| Measurement | Ordinary forward | Averaged return | Branchwise return |
|---|---:|---:|---:|
| Δ(A), primary | 0 | 1/2 | 1/2 |
| K(A), secondary | 0 | 0 | 1 |
| Δ(F) | 1/2 | 1/2 | 1/2 |
| K(F) | 1 | 1 | 1 |

## Decisions

Run 12 complete shuffled blocks with both seeds, three p values, both masks and route choices, 160 shots per PUB, 46,080 shots total. Shuffle seed 2026121308. Report two-sided 99% Student intervals across blocks. Flag each early statistic separately for follow-up if its interval excludes zero or magnitude exceeds 0.05. Control targets are Δ(F)>0.35, K(F)>0.75, final write accuracy >0.9 and vacated source agreement with A >0.8. Report the B and U populations at each p. The statistical intervals do not model every possible shared-electronics effect or guarantee the nominal source probabilities. No correlation alone determines causal direction.
