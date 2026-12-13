# P22 · A late intervention on an open classical message channel

**Prospective experiment without a quantum processor.** Test a stronger classical boundary hypothesis than [P12](12-memory.md). A packet has already been sent, publicly recorded and left in a queue. Only later are two settings released. One decides whether the original return direction stays open. The other chooses a transformation of the queued word. A receiver actually sends one response. The experiment asks whether continuing the very same named channel produces a statistically different early record from an interrupted channel.

## What is physical here

The test uses real Linux messages, clocks, endpoint objects, queues and interruption calls on the current computer. No quantum state, time machine or alternative physical law is simulated. There is no hardware port dedicated to transport to the past. Kernel objects have verifiable software identities. They do not establish that the same electron, memory cell or timelike trajectory persisted. A return to an endpoint is normally a later event. The test challenges a specific conjecture that endpoint continuity itself can enforce a return constraint. The complementary route is an intervention at the operating system level. The host still knows both endpoints.

## Boundary alternative and forward control

Write an early two-bit word y=(a,d) and a later pair of setting bits z=(u,v). For a queued packet, calculate its ordinary response once using XOR.

    F_z(y) = (a XOR d XOR u, a XOR d XOR v).

There is no search or feedback iteration. The mathematical map satisfies F_z(F_z(y))=(v,u), hence its unique invariant probability distribution is concentrated on (v,u). This follows even for mixed populations because the second composition has constant output. The program never uses that identity to supply the initial word. It serves as a separate decoder after data collection.

If an active return to the original endpoint enforced the full autonomous boundary **within each assigned setting**, the early packet would equal its response on every connected trial. Under ordinary operation with independent uniform z, the agreement chance is 1/4 for every early y, regardless of its bias. A model that averages z before imposing stationarity gives a uniform marginal and need not favor the chosen word. The comparison addresses the former law. It is not a general test of all causal loops.

## Acquisition

1. Open two distinct Unix sequenced-packet socket pairs for each of 2,048 trials. Use one process and keep all 8,192 descriptors open. Hash the ordered list of device and inode pairs, requiring uniqueness, without publishing the identifiers. A preflight checked capacity and a basic request and reply. It used no challenge data.
2. On the original pair take four consecutive elapsed times, each covering four request–reply handshakes using the monotonic performance clock. Encode a=1 if the second is longer than the first, d=1 if the fourth exceeds the third. Send y into the original queue and a one-byte placeholder into the other. Publish the complete initial record without consuming either queued message.
3. Use the first whole UTC minute T at least 180 seconds after GitHub reports the public push containing the record. The eight route blocks come from [NIST Beacon v2](https://beacon.nist.gov/home) at T through T+7 minutes. Use the high 256 bits of each signed output, most significant first. One means connected. Two consecutive [drand mainnet](https://api.drand.sh/info) pulses per minute provide z, starting exactly at T, ending T+450 seconds. Take consecutive pairs of bits, most significant first. No replacement dates are allowed.
4. Verify the 8 NIST RSA signatures, output hashes and adjacent previous-output links against [pinned public verification parameters](../data/nist-signature.json). Verify all 16 chained drand BLS signatures and output hashes. Verify order, time and the committed record. A slow endpoint may be retried for the same signed records. No response is sent until verification succeeds.
5. Retrieve the two outward messages. Disable the write direction of the unchosen reply socket with shutdown. Compute F_z on the received y, once. Send it back over the original channel if connected and the spare if interrupted. Record the response word, the closed channel read and elapsed delivery time. Check the endpoint digest again. A blocked read, changed identity, changed packet, wrong answer, response on the disabled path or failed timing check invalidates the experimental interpretation. Report failures, without replacing or excluding individual trials.

## Statistics

Primary score X is the number of connected trials satisfying y=F_z(y). In each minute g, condition on the number n_g of connected routes and the number m_g of agreements among all 256 records. Under independent exchangeable routes in the minute, X_g is hypergeometric with population 256, m_g marked and n_g drawn. The exact upper tail of X=ΣX_g is obtained by integer convolution with independent route blocks. Report its conditional mean, two-sided absolute-distance tail, both rates and their difference. Flag a positive excess for investigation at upper p≤0.01 with all integrity checks passed. Retain and report negative departures as well. No optional stopping.

For a second calculation preserve every bit position and permute entire route blocks across minutes, enumerating all 8! assignments. This requires exchangeability of eight whole route blocks relative to the records, with no independence assumption inside a route block. A direction supported at 0.01 by both procedures would warrant a new independent replication before interpretation. Also report the pooled absolute-deviation binomial tail around 1/4 conditional on fair independent drand mask bits.

Cryptographic verification establishes correspondence to public signatures, conditional on trusted verification parameters. It cannot certify physical randomness, independence of organizations, absolute clock accuracy or the absence of all prior access. Neither test alone could establish a literal CTC. Any positive effect would require independent timing, control hardware, causal isolation and separately identified transport.

[Acquisition](../packets.py) · [public-source verification](../sources.py) · [exact calculations](../packet_stats.py).
