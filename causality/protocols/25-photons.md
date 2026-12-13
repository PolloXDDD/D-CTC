# P25 · Can a pair of stations in a quantum SWITCH exchange both fresh inputs?

**Retrospective analysis plan.** [Qu et al.](https://doi.org/10.1126/sciadv.aee9271) report a violation of a Bell-like causal inequality by a quantum SWITCH. Their article and [Dryad measurements](https://doi.org/10.5061/dryad.8kprr4z24) are already available. The first table, descriptions and reported four-party result were inspected before this plan. The two-station estimates and convex decompositions below have yet to be computed. These are external photonic experiments.

## A stronger operational demand on the proposed return line

Call the two internal laboratories 1 and 2. They receive fair independent bits x1,x2 and yield a1,a2. If each could use a controllable return channel to copy the other station’s input within the same run then both guesses could be freely made correct. A choice-preserving bidirectional link with perfect transfer would give G=1 where

    G = average over x1,x2 of P(a1=x2 AND a2=x1 | x1,x2).

For any fixed order, the first laboratory cannot guess the other fair, independent setting above one half. Counting only their joint success can never increase that probability. A setting-independent mixture of the two orders has the same bound G≤1/2. See the causal guessing game in [Branciard et al.](https://arxiv.org/abs/1508.01704). Also report each separate success rate. An excess in each separately can be attained by alternating the direction of ordinary communication. Some consistent loops would not support either task. There is no universal implication from a Deutsch boundary to this particular joint score.

## Data reduction

Read all 16 probability and uncertainty tables from Dryad version 448155. Use the authors’ ordering x1 x2 y z and a1 a2 b c. Verify digests, probability range and residual per input row, retain every value, and report raw scores before correcting decimal normalization. Normalize each measured probability vector by its full sum for the second pass. Weight the four freely specified input bits uniformly. No outcome selection.

Reconstruct the van der Lugt–Barrett–Chiribella (VBC) quantity for the full table,

    P(b=0,a2=x1 | y=0) + P(b=1,a1=x2 | y=0) + P(b XOR c=yz | x1=x2=0).

Compare with the paper's reported terms and bound 7/4 under its joint assumptions. If the numbers differ appreciably, check input weighting and compare to the source. Compare separately with the aggregate score from [Guo et al.](https://doi.org/10.1126/sciadv.aee2912). The latter paper reports terms, which cannot by themselves reconstruct an arbitrary pair marginal.

## An explicit test of both ordinary orders

Ignore b,c without conditioning on them and average uniformly over y,z to obtain Q(a1,a2 | x1,x2). Test whether the *entire reduced table* can be explained by choosing a forward order before x1,x2 are drawn.

For 1 before 2, enumerate the four binary functions a1=f(x1) and the sixteen binary functions a2=g(x1,x2), allowing the later station full ordinary communication from the earlier. This gives 64 deterministic columns. Reverse indices to obtain 64 more. These span all two-station causal distributions in this scenario since shared randomness can select response tables and the earlier outcome is fixed by the earlier input given a table. Seek nonnegative weights with total one and exactly Q as their convex combination. Optimize the minimum and maximum possible weight of order 1 before 2, and verify any feasible endpoint witnesses and dual inequalities using rational arithmetic. If infeasible, report the smallest uniform residual and a separating witness. Do not project data before testing.

A formal explanation of a reduced table need not extend to the spacelike-separated observer, the control measurement or the four-party distribution. Test each fixed external setting pair as a diagnostic, with no conditioning on recorded measurement results. Retain changes when the other settings are summed out. The public tables contain rounded probabilities and marginal uncertainties without the full covariance matrix, complete shot logs or a causally independent early timestamp. Report scores as point estimates. Use the quoted errors for a deterministic perturbation check, with normalization and nonnegativity. Do not infer a sampling confidence level from a rectangular perturbation or present derived counts as observations.
