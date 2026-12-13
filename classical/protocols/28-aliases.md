# P28 · Is the relevant boundary an address, a memory object or neither?

**New prospective classical test.** Combine the public time order of [P22](../../series2/protocols/22-packets.md) with the nontrivial distributional condition of [P24](24-atomic.md). Distinguish a second name for the same memory from a separate equal-valued object. The putative law would impose a stationary distribution on a shared memory operand when the result is returned to its storage object. An alternative requires the exact same virtual address. We know of no verified mechanism that does either.

## Physical intervention and predictions

Create two independent Linux in-memory files of 131,072 bytes, each with two simultaneous shared mappings. Use mlock on all four views and retain all mappings and file descriptors throughout the acquisition. A preflight on empty test objects confirmed this capability. Reserve 2,048 positions at 64-byte intervals. Draw each initial three-bit word x from RDSEED bits 0,1 and the OR of bits 2 and 3. Its ordinary high bit is one with probability 3/4 for independent fair bits. Write it to the first mapping of each object. Read the original through its first mapping. Require equality of both full file images under four mapped reads and two separate file reads. Publish the initial words and hashes before the interventions are determined.

After the public choices a single locked XADD acts on each selected byte. Its increment is (x AND 6) + 1 + 2z. The chosen three-bit subsystem is the low three bits. The higher bits retain ordinary carry information in the archived records. The induced low-bit operation is

    F_z(x) = 2x + 1 − (x mod 2) + 2z     (mod 8).

It reverses parity, so there is no consistent single word. Inputs of equal parity merge within two mathematical applications, and the even and odd recurrent labels are 2−2z and 5−2z modulo eight. Their equal mixture is the unique stationary distribution for fixed z. These four pairs partition the eight labels. The source never looks them up. There is no iteration in acquisition. The original early word belongs to the chosen pair with probability 1/4 for any x under an independent uniform setting. Under the proposed setting-specific boundary this probability would be one on the connected route. Averaging z *inside* the proposed map instead produces a unique uniform distribution on all eight words. This predicts an early low-half frequency 1/2 on a connected route, versus 1/4 for the stated ordinary source. The two specifications make different predictions.

## Late assignments

Use the first whole UTC minute T at least 180 s after GitHub records the public push of early.json. Use eight consecutive signed NIST pulses starting at T and sixteen consecutive signed drand mainnet rounds starting at T. Pair the outputs in one-minute blocks as in [P22](../../series2/protocols/22-packets.md), with an extra route bit.

* NIST bits 0–255 select the memory object R. One is the original. Zero is the separate copy.
* NIST bits 256–511 select the alias A. Zero is the first address and one is the alternative address of that object.
* The two drand outputs per minute provide consecutive two-bit z values, using the most significant bits first. All 512 bits of each stream are used once per minute.

No choice substitution. On an HTTP failure retrieve the same pulses again while keeping the mappings alive. Require all signatures, clock indices, chain links and the seven adjacent NIST precommitment checks before writing. Check the addresses and file identity tuples by digest. Record the returned old byte, four mapped readbacks, local elapsed time for each operation and two independent file reads of all positions including unused padding. A mapping or byte mismatch, premature operation, incomplete record, invalid timing or unverified source defeats a clean interpretation. Keep all anomalous observations.

## Predefined scores

Count the following three events in the indicated groups. For each, condition separately in each minute on the number of marked words and the assigned group sizes. The null assumes exchangeability of the assignment bits under that conditioning and independence of the eight blocks. Sum the eight independent hypergeometric counts by integer convolution.

1. Number of early words in the chosen pair on the original backing, versus the separate copy.
2. Among those assigned to the original backing, number in the chosen pair via the original address versus its alias.
3. Number of low-half early words on the original backing, versus the separate copy.

Use upper tails and a familywise 0.01 threshold divided by three. Report two-sided distances from the conditional mean too. Independently permute whole 256-bit assignment blocks in all 8! orders. For comparison two, hold the original-backing and hit indicators fixed and permute the eight intact alias bit blocks. This assumes exchangeability of the complete alias blocks conditional on the other choices. Require both upper tails at or below the chosen threshold for a candidate. A discrepancy in either direction merits a source check and independent follow-up. The tests cannot certify the sources' physical independence.

Memory locking prevents ordinary paging in the guest under the OS guarantee. Aliased readbacks test shared backing at the operating-system interface. Neither proves that the same physical chip, electron or quantum state persisted. A public commit orders the disclosed words relative to signed releases conditional on the services and clocks. Any apparent return would still require independent laboratory evidence.

[Native instruction](../alias.c) · [acquisition](../alias.py) · [exact tests](../alias_stats.py).
