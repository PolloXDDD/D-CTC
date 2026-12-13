# P22 · Interrupting a live classical message channel after publication

**New physical computer experiment, without a quantum processor.** We sent actual Unix sequenced packets and held them in their original queues for 715.99 seconds. The device was a cloud computer. The defined intervention was on kernel endpoint objects. The test identifies continuity at that level only. No spacetime path was independently identified.

[Prospective protocol](../protocols/22-packets.md) · [first public words](https://github.com/PolloXDDD/D-CTC/commit/8d4defdf606d32da76c7b3a0741e1b0ff707835c) · [all public pulses](../data/p22-first/pulses.json) · [complete return record](../data/p22-first/late.json) · [analysis](../data/p22-first/analysis.json).

## Sequence on 13 December 2026

| UTC | Event |
|---|---|
| 16:44:33.982 | The process began its endpoint identity check and early timed handshakes. |
| 16:44:34.137 | All 2,048 two-bit packets and matched placeholders were queued. |
| 16:44:40 | GitHub registered the [push](../data/p22-first/push.json) containing all original words and their four elapsed times. |
| 16:48:00 | First designated NIST and drand pulses, 200 s after the public push. |
| 16:55:00 | Last designated NIST pulse. |
| 16:55:30 | Last designated drand pulse. |
| 16:56:30.124–16:56:30.189 | The process retrieved the queued packets, disabled the unchosen return directions, sent the answers and checked deliveries. |

The first retrieval attempt returned an HTTP error. All original sockets remained open. The retry obtained exactly the same designated times, with no alternative pulse and no additional experimental batch. All 8 NIST signatures, output digests and 7 adjacent links passed, as did the 16 chained drand signatures and digests. Each of the 8 NIST pulse records was also downloaded separately and compared. The endpoint digest was unchanged before and after the intervention. Every stored word, assigned setting, returned byte and closed-path read passed in all 2,048 trials. The local delivery clock measured positive intervals of 1,817 to 214,647 ns, with median 2,827 ns. These durations include operating-system overhead and do not measure a fundamental propagation time.

## Did the route affect the early words?

The response uses the parity of the queued word and two bits of drand data. The response was evaluated once. If returning on the same live connection forced consistency of the packet for each assigned operation, all connected replies should equal the published word. With a fresh independent uniform setting the chance is one quarter for each initial value.

| Physical message route | Matches | Total | Frequency |
|---|---:|---:|---:|
| Original channel connected | 258 | 996 | 25.90% |
| Original reply direction shut, alternative open | 260 | 1,052 | 24.71% |
| All trials | 518 | 2,048 | 25.29% |

The difference was +1.19 percentage points. The expected number of connected hits conditional on the eight minute tables was 251.59. We observed 258. The primary exact upper tail was 0.273157 and the two-sided absolute-distance probability was 0.540341. Permuting all 40,320 assignments of intact route blocks gave an upper tail of 0.276017 and a two-sided probability of 0.512922. Neither reached the prospective threshold of 0.01. The separate pooled binomial check around 1/4 gave p=0.778976.

The early labels were **very uneven**. There were 1,093, 869, 82 and 4 instances of 00, 01, 10 and 11 respectively. Their corresponding hits were 279, 216, 22 and 1. We did not rebalance, filter or relabel them. The first exchanges on new sockets could take longer. The condition on the earlier data is important. The primary route test needs exchangeable routes within each minute conditional on the observed agreement pattern. The independent check treats a minute as a unit. Neither relies on a uniform source of early labels.

## Additional limits, computed after observation

For an explicitly **intermittent model**, let each connected trial independently enforce a perfect return with probability λ, otherwise giving probability 1/4. The connected match probability is q=1/4+3λ/4. Inverting the lower binomial tail for 258 of 996 yields a one-sided 99% upper limit q=0.29276 and λ=0.05701. This is a conditional limit for this model. It has no universal interpretation as a fraction of time travel.

To illustrate the cost of dependence, suppose instead that perfect behavior turns on for entire independent minutes. None of the eight minutes had every connected return correct. Under that second model the corresponding 99% upper limit for activation is 1−0.01^(1/8)=0.43766. Power drops substantially. These are separate assumptions and retrospective diagnostics. [Calculation](../packet_limit.py) · [limits and precommitment checks](../data/p22-first/limits.json).

## Verification details

The [NIST Beacon 2.0 service](https://beacon.nist.gov/home) supplied chain 2, pulses [2061970](https://beacon.nist.gov/beacon/2.0/chain/2/pulse/2061970) through [2061977](https://beacon.nist.gov/beacon/2.0/chain/2/pulse/2061977). The [chained drand source](https://api.drand.sh/info) supplied rounds [6724982](https://api.drand.sh/public/6724982) through [6724997](https://api.drand.sh/public/6724997). Both verifiers were checked before publication against earlier public observations. These are different services. Unpredictability and independence remain assumptions even with valid signatures and chains.

The [NIST draft](https://nvlpubs.nist.gov/nistpubs/ir/2019/NIST.IR.8213-draft.pdf) describes the field order. In the deployed cipherSuite 0 records, direct checks on a pre-study pulse established 32-bit byte lengths, 32-bit external status and 64-bit chain and pulse indices, all big-endian. RSA PKCS#1 v1.5 with SHA-512 authenticates the encoded fields. The output is SHA-512 of the encoded message followed by the raw signature, without adding a length to that signature. All eight selected pulses verified under this encoding. A post-acquisition check also confirmed all seven adjacent precommitments to the next local random value. For NIST the public parameters were pinned from a certificate retrieved over HTTPS before acquisition and checked against its SHA-512 fingerprint. For drand the verifier uses the pinned BLS public key.

The [primary decoder](../packet_stats.py) uses the algebraic fixed-word identity only on the recorded data. A [second decoder](../packet_recount.py) compares the actual response to the queued word, re-reads both streams from raw bytes, uses SciPy hypergeometric probabilities and independently enumerates complete-block assignments. It reproduced the counts and probabilities to floating-point precision. [Recount](../data/p22-first/recount.json) · [replay instructions](../../REPRODUCING.md).
