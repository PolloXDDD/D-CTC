# P06 · Commit an earlier register before a public, unpredictable write

**Status before acquisition.** This exploratory hypothesis is intentionally stronger than Deutsch consistency. A reset, a queue interval many orders of magnitude longer than T₁, and possibly unrelated intervening uses separate the jobs. There is no established physical mechanism connecting them. The test addresses a conjectured relation across that separation. It cannot test a proposal requiring an uninterrupted coherent wire.

## Proposed law and boundary

Suppose the same physical address and a repeated delay tag can couple the later output of a marked exchange to the input of a marked read, even across hardware resets. The two experimental boundaries are defined by the paired jobs and slot assignments below. On the tested Z populations take

    τ_early = (1−λ)σ + λ Φ_b(τ_early),     0 ≤ λ ≤ 1,

where σ is the equatorial probe and the late exchange is the replacement map Φ_b(τ)=|b⟩⟨b|. The full return hypothesis has λ=1 and yields the Deutsch fixed point for this write. λ=0 is the ordinary independent case. The signed early alignment has ideal expectation λ if the challenge is uniform and the preparation is balanced. Intermediate values describe a potential anomalous influence, not a D-CTC. No new law is asserted. Identifying the same physical memory by address and tag is an extra assumption. No coupling is known to persist or to recognize job labels. An unexpected correlation could also arise from a common cause or from failure of the challenge procedure.

## Protocol fixed before the first job

1. On ibm_fez use eight separated adjacent pairs (C,S) in order (22,23), (58,71), (142,143), (147,137), (114,115), (122,123), (98,111), (94,95). There are 32 slot settings t=0,…,31. The marker on each C is X, wait 16(t+1) dt, X. This is a duration tag, not proof of a resonant physical connection.
2. In the early job, follow the marker with H and read Z on C. Run 64 shots per slot, 2,048 shots in total. Retain every one of the 16,384 early bits. Shuffle slots with seed 2026121306. Push the complete early data, manifest and job ID to the public main branch before selecting the challenge. Use the first push containing these shots. No rerolling after inspecting the results.
3. Use the GitHub repository activity timestamp T of that push, in whole Unix seconds. Use the first drand chained mainnet round n whose nominal release is at least T+90 seconds. Specifically n=1+ceil((T+90−1595431050)/30). Use only that round. Verify the BLS signature under the pinned mainnet key on the digest of the previous signature concatenated with the eight-byte big-endian round. Check that SHA-256 of the signature equals the randomness. Save the signed pulse and the public push reference. If delayed, retrieve the same round later. Never substitute another.
4. Slot t receives byte t of that 32-byte digest. Pair i receives bit 7−i, most significant first. Submit a new job only after verification. Apply the same marker on C, set the adjacent S from that challenge bit, SWAP into C, read both wires. Run 64 shots per slot with order seed 2026121366. Fresh initialization is enabled in both jobs. Report actual write accuracy. Target >0.90. Also report the old wire's zero fraction and the early and late scores after cyclically shifting the assigned slot by one. These are diagnostics, not alternative primary tests.

## Exact conditional test

For each of the 256 addresses let w_i be the number of early ones minus the number of early zeros. Let z_i=2b_i−1. The primary statistic is S=Σ_i w_i z_i / 16384. Given the already published w, calculate the exact two-sided probability under independent fair challenge signs using the coefficients of

    ∏_i (x^w_i + x^(−w_i)) / 2^256.

Sum all coefficients with |exponent| at least as large as observed. Use integer convolution. No independence assumption about early shots is needed for this conditional test. Treating all 16,384 bits as independent challenges would be incorrect. Flag a two-sided p below 0.01 or |S| above 0.05 for follow-up. Report the maximum possible |S| for these committed data, Σ_i |w_i| / 16384, and the conditional standard deviation √Σ_i w_i² / 16384. There is no postselection or replacement of challenges by observed late bits.

The calculation assumes an honest, previously unpredictable uniform beacon digest independent of the committed observations under the null. Signature verification alone establishes neither unpredictability nor physical independence. The GitHub event provides an externally checkable publication time subject to trust in GitHub. A Git author date alone is inadequate. The late reference is a classical intervention through an IBM program. Even a significant result would require ruling out data handling, beacon compromise and common causes, and reproducing the effect with a separate lab. It would not establish the geometry or the Deutsch product condition.
