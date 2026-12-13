# P24 and P24R · A real byte update with no self-consistent single word

**New classical observations.** We performed 786,432 locked additions on a cloud CPU across one original run and two follow-ups. All additions reversed parity, which makes each individual output different from its input. The distributional boundary remained testable. We did not find it. We did find a slight serial pattern in the initial route settings. A targeted replication on the same system did not reproduce it.

[Registered interaction](../protocols/24-atomic.md) · [C source](../atomic.c) · [first data](../data/p24/) · [replication design](../protocols/24r-repeat.md) · [A](../data/p24a/) · [B](../data/p24b/).

## Prediction and acquisition

The late byte sets both an operation and its destination. For a given label z the function on the selected byte is F_z(x) = 2x + 1 − (x mod 2) + 2z modulo 256. Each of its 128 settings has precisely one recurrent pair, within which it alternates. The pairs are disjoint. The subject of the experiment was **one actual addition**. Its proposed self-consistency condition would constrain the *earlier* value's distribution before the change. Each ordinary seed can be one of 256 values. We did not look up a cycle, iterate to equilibrium or load the answer.

The [first protocol push](https://github.com/PolloXDDD/D-CTC/commit/9b1db4924877c370acfabbb03c3649929108195f) was registered at 17:07:09 UTC on 13 December 2026. Its executable reported a first-run interval from 17:07:21.849 to 17:07:22.361 by the local clock. The program read the same byte from two distinct aligned locations before requesting a new RDSEED word. It used the low eight bits of this second word to choose between the original address and its copy and to select z. Both paths used the same locked instruction. A third read checked both addresses.

## First run

| Observation | Updated original | Updated copy |
|---|---:|---:|
| Trials | 131,090 | 131,054 |
| Early byte in chosen pair | 1,026 (0.7827%) | 1,024 (0.7814%) |
| Early high bit | 98,463 (75.11%) | 98,304 (75.01%) |
| Updated byte in chosen pair | 2,050 (1.5638%) | 2,114 (1.6131%) |
| Updated high bit | 65,543 (50.00%) | 65,197 (49.75%) |
| Updated parity reversed | 131,090 | 131,054 |

**Choice-specific boundary.** Returning the distribution separately for the selected operation predicts 100% early membership on the original route. An independent fair label gives 1/128 = 0.78125%, even for a biased input. The original route's 99% exact interval was [0.7214%, 0.8476%]. Of all 2,050 early hits, 1,026 were on the original. The registered route comparison gave one-sided p=0.491190, two-sided p=0.982380.

**Label averaged inside the operation.** With a fixed connected route the averaged transition forces a uniform stationary byte. In contrast, the upstream source ordinarily has a high bit about 75% of the time. The early high bit differed from the later route bit 130,931 times in 262,144 trials. The uniform-on-original hypothesis predicts 62.5%, the forward null 50%. We measured 49.946%, with a 99% exact interval of [49.694%, 50.198%]. The upper tail was 0.709777 and the two-sided probability 0.583123. Neither primary test reached the threshold of 0.005.

The difference between the **early** and **late** rates matters. For any input there are two labels for which its updated byte is in the selected pair. The expected rate after one ordinary change is therefore 1/64. The high bit after the operation is also fair for a uniform label. Both features appeared in the output. Neither followed in the early values. All 128 blocks, original and swapped address roles and every row are retained. The original-address hit counts ranged from 3 to 16 per block and the copy counts from 1 to 20.

## A source check that required another measurement

RDSEED returned a not-ready flag 1,473,493 times in the first run. The acquisition code retried these instructions before accepting a word. It never replaced a valid byte. The histogram of late bytes gave Pearson χ²=213.57 for 255 degrees of freedom (upper p=0.972). Adjacent disjoint pairs agreed in the label 987 times out of 131,072 (two-sided p=0.252). The route bit agreed **65,070** times (49.644%, two-sided p=0.01012). With a one-row shift there were 65,528 agreements out of 131,071 (49.994%). This was an exploratory diagnostic among several comparisons. It concerns a sequence of settings. It contains no measurement of a return to an earlier event.

We [registered a directed repeat](https://github.com/PolloXDDD/D-CTC/commit/1ea8e960c17cc29ba8fd76a569059110594bd537) at 17:10:07 UTC. Two further executions of the same binary ran from 17:10:20.838 to 17:10:22.077. We analyzed them after both finished. All three files passed every check on reads, additions, parity, untouched copies and local time order.

| Follow-up | Equal routes, disjoint pairs | One-row shift | Original vs copy hits | Boundary p for pair / high bit |
|---|---:|---:|---:|---:|
| A | 65,455 / 131,072 | 65,920 / 131,071 | 1,007 vs 1,044 | 0.7993 / 0.0498 |
| B | 65,774 / 131,072 | 65,649 / 131,071 | 998 vs 1,017 | 0.6720 / 0.6935 |

[The predefined comparison](../data/replication.json) used only the new data. It gave 131,229 agreements among 262,144 pairs, 50.060% with a 99% interval of [49.808%, 50.312%]. The lower-tail probability was **0.730800**. The observed deficit did not repeat. The other p-values in this table are descriptive.

## Conditional sensitivity and the physical boundary

Two retrospective calculations use independent trials and a mixture with a perfect boundary on a fraction λ of trials. Let q be the early membership probability on the original route. In the setting-specific model q=(1+127λ)/128. In the label-averaged model the probability of a differing high bit and route is 1/2+λ/8. Separate 99% one-sided binomial inversions on the first run give λ≤0.000604 and λ≤0.01389 respectively. These numbers apply to the specified ideal signatures, without error or dilution other than the mixture. They are not universal bounds on closed timelike curves.

The local timing marks for the first run gave a median of 506 counter ticks surrounding the late draw and 116 ticks surrounding the subsequent computation and update. The guest exposed RDSEED and RDTSCP and allowed process affinity. A hypervisor can mediate the instructions. The ticks do not certify a physical source, a time of entropy creation or continuity of a silicon element. The update itself is a genuine computer operation at a logical address. No independent backwards carrier or quantum coherence was identified.

## Reproduction

[Full data replay](../../REPRODUCING.md#locked-classical-byte-updates). The [primary program](../atomic.py) uses the analytic pair formula on measured input bytes. An [independent decoder](../atomic_recount.py) reads actual update results, checks for a return in two mathematical applications and sums the fair binomial tails with integers. The two p-values agree within 10⁻¹³. [Original recount](../data/p24/recount.json) · [replication calculation](../replication.py). These cross-checks are calculations on archived measurements.
