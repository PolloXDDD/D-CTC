# P11 · The selected fluctuation did not reproduce

**Physical replication.** After the exploratory +0.04167 at π/16 in P09, we locked [two new runs](../protocols/11-repeat.md) with 20,480 fresh trials per angle on each device. Both returned all data. The earlier estimate was selected from five angles. It is shown for context and is excluded from the replication tests.

| Run | Memory A at π/16 and 99% interval | A(π/16)−A(0) | Q(π/16)−Q(0) |
|---|---:|---:|---:|
| [P09 original](../results/p09-fez/) | +0.04167 [−0.00715, 0.09048] | +0.02188 | +0.03750 |
| [P11 same device](../results/p11-fez/) | +0.00098 [−0.01887, 0.02083] | +0.00215 | +0.03857 |
| [P11r different device](../results/p11r-kingston/) | +0.00762 [−0.00766, 0.02289] | +0.01074 | +0.04063 |

The positive control is resolved on both processors. Its 99% block intervals [0.02914, 0.04801] and [0.03109, 0.05016] both contain the ideal exchange increment sin²(π/16)=0.03806. Neither device has a positive lower limit for the primary memory alignment or its angle contrast. Both new primary intervals exclude the selected original point estimate. This does not by itself test equality of the underlying effects. Variation across small samples and selection of the largest positive point are plausible explanations. The claimed same-direction replication criterion did not pass.

Job [dcf16bl97ukc738t6nj0](https://quantum.cloud.ibm.com/jobs/dcf16bl97ukc738t6nj0) on ibm_fez and [dcf16l7amn1s73as7e20](https://quantum.cloud.ibm.com/jobs/dcf16l7amn1s73as7e20) on ibm_kingston each used 13 QPU seconds. The two tests share the same software, investigators and vendor.
