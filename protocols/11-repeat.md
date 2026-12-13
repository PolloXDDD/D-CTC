# P11 and P11r · Prospective check of a selected weak-angle fluctuation

The [P09 sweep](../reports/09-exchange.md) had no primary flag. Looking *afterward* at the five individual settings, k=1 gave the largest positive alignment, +0.041667 on 3,840 shots. A two-sided t comparison with zero using the 12 block contrasts gives about 0.02254 before any correction. Bonferroni adjustment over just the five angles gives 0.1127. This is a multiple-comparison caution, not evidence of an anomaly. It motivates a targeted replication with fresh data.

## Locked design

Reuse the exact P09 arm 0 implementation with k=1 (π/16) and k=0, both b and s settings. Match the original (C,M,L)=(23,24,22) on ibm_fez and repeat on ibm_kingston (105,106,117). Use 20 shuffled complete blocks on each, seeds 2026121311 and 2026121351 respectively. Each circuit receives 256 shots, or 20,480 trials per angle per device. Retain all 81,920 new shots. With independent fair shots the nominal standard deviation of signed agreement is 1/√20480 ≈ 0.00699 per angle. The actual intervals use complete blocks to allow some extra variability.

The primary for each processor is the signed memory alignment at k=1. Report k=0, the contrast A(1)−A(0), and Q(1)−Q(0) as diagnostics. Require a positive Q change with a 99% interval entirely above zero to resolve the exchange control. Flag a same-direction replication only if both primary 99% block Student intervals have positive lower bounds, and distinguish that from the stronger condition of both angle-minus-zero effects being positive at this precision. Report all outcomes even if the controls fail. Do not pool the pilot into the new tests. No repeated sampling based on the new results is planned.

A small reproducible offset could still reflect drive leakage or crosstalk. Even the pilot effect was far below the unit alignment of the full-return model. This test investigates reproducibility, not the existence of a time machine.
