# P06 · A future public challenge failed to predict committed bits

**Physical observation plus externally ordered intervention.** Both runs used ibm_fez with fresh initialization. The [hypothesis and analysis](../protocols/06-temporal.md) were committed before either job. The actual temporal separation is part of the test.

| UTC on 2026-12-13 | Event and evidence |
|---|---|
| 03:20:18.078 | Earlier job [dcf0tqgm0k8s738n4rtg](https://quantum.cloud.ibm.com/jobs/dcf0tqgm0k8s738n4rtg) finished according to [IBM metrics](../results/p06-early/audit.json) |
| 03:20:45 | GitHub push event 54447533589 published [all early bits](https://github.com/PolloXDDD/D-CTC/commit/063e25f3a6032fc3ddda25e75ecde092398c6aa1) |
| 03:22:30 | Scheduled release of [drand round 6723371](https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce/public/6723371), determined by the 90-second minimum gap |
| 03:22:44.439 | IBM created later job [dcf0v10m0k8s738n4tpg](https://quantum.cloud.ibm.com/jobs/dcf0v10m0k8s738n4tpg) after signature verification |
| 03:22:52.151 | [Later job finished](../results/p06-late/audit.json) |

The recorded BLS signature and SHA-256 digest verified. The earlier job and the later job each returned 2,048 shots, with eight address bits per shot. Each job ultimately reported 3 QPU seconds. The early [initial receipt](../results/p06-early/receipt.json) retains the pending usage value of zero. Final values come from the audit.

| Check | Result |
|---|---:|
| Earlier agreement with later challenge | 8,211 / 16,384 = 50.116% |
| Primary signed alignment | +0.002319 |
| Null standard deviation conditional on early data | 0.008483 |
| Two-sided exact probability under uniform independent challenge signs | 0.796140 |
| Largest possible absolute alignment with these committed bits | 0.108521 |
| Actual later write accuracy | 16,061 / 16,384 = 98.029% |
| Vacated source zero rate | 95.062% |
| Early and late signed alignments with one-slot shift | 0.000122 and 0.057251 |

The shifted late score merits a check. The 256-bit challenge has 132 ones and signed autocorrelation 0.0625 at the one-slot offset. Correct writing alone would therefore give 0.0625 on this control. The measured 0.05725 is close to that value.

The early score did not trigger follow-up. Its exact tail uses 256 randomized settings, including addresses with zero weight. Integer coefficient convolution and independent packed-integer polynomial multiplication give the same tail numerator. A second bit-order decoder reproduces the count. The public data are incompatible with a full-strength, consistently registered overwrite for this address rule. They do not constrain an uninterrupted interaction across a short interval. There is no evidence of an unbroken quantum memory across the two jobs.

## Verification

Run `python -m dctc.temporal` and `python -m pytest -q`. [Challenge record](../results/p06-challenge.json) · [computed tail counts](../results/p06-temporal.json) · [earlier shots](../results/p06-early/shots.jsonl) · [later shots](../results/p06-late/shots.jsonl). GitHub may age out push events. The recorded timestamp is a service observation and is not itself a cryptographic timestamp. While available, the event can be checked via the [public activity API](https://api.github.com/repos/PolloXDDD/D-CTC/activity?activity_type=push&per_page=100). The beacon signature authenticates the round against a pinned public key.
