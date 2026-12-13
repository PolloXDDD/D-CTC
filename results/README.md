# Reading the hardware archive

Start with [all-jobs.csv](all-jobs.csv) for **all completed** IBM jobs, including the [second series](../series2/data/). Each row links a plan commit and its archived GitHub push event to the provider job, UTC scheduling and completion times, usage and SHA-256 of the complete ordered bit file. The folder column is relative to the repository root. The original [jobs.csv](jobs.csv), [counts.csv](counts.csv) and [sensitivity.csv](sensitivity.csv) refer to the first series only. [Second-series counts](../series2/data/counts.csv) are separate.

The [rejected first submission of P20](../series2/data/p20-kingston/failure.json) returned no shot records and is tracked separately. The activity log retains both the first plan and the later packing amendment. The completed totals use the final QPU charges for jobs with data.

## Inside each completed IBM run directory

| File | How to read it |
|---|---|
| `manifest.json` | Protocol, physical layout, field order, shots per circuit, software versions, acquisition options, shuffle seed, ordered schedule and a pre-submission calibration snapshot. The snapshot does not describe every instant of execution. |
| `circuits.json` | Physical OpenQASM 3 listings indexed by comma-joined values in `circuit_key` order. Repeated schedule rows can use the same listing. |
| `job.json` | IBM Runtime identifier captured on submission. Public redacted receipts are here even if an IBM dashboard requires authorization. |
| `shots.jsonl` | One JSON record per submitted work item, called a PUB by Qiskit. The zero-based `pub` selects a schedule row. Each bit string is one classified readout in returned order. File hashes include line breaks. |
| `receipt.json` | Initial completion receipt, status, total shots, first reported usage and file digest. An initial usage of zero can mean accounting was still pending. |
| `audit.json` | Number of programs matched on a second download, digest of the newly downloaded bit records, UTC timestamps and **final** QPU charge. These supersede pending usage in the receipt. |
| `timing.json` | Execution chunks and work item indices, with no individual shot timestamps. |
| `analysis.json` | Per-block estimates, interval endpoints and decisions. P06 has one paired analysis in [p06-temporal.json](p06-temporal.json) and the [signed pulse](p06-challenge.json). |

Qiskit prints the high bit on the left. For example, the [P01 register](p01-fez/manifest.json) is AFLR from low to high, so a displayed string is RLFA. The low bit of `int(bitstring,2)` is A. The count tables store that integer, the order **as displayed**, the count of exact duplicates within each PUB, and all settings in that schedule row. Blank parameter columns are irrelevant to that design. Counts omit zero-frequency strings. Use the JSONL files to preserve order.

## Classical register meanings

| Design | Low to high | Meaning |
|---|---|---|
| [P01](../protocols/01-swap.md), [P02](../protocols/02-branch.md), [P04](../protocols/04-loss.md) | AFLR | Early carrier, final carrier and left and right sources |
| [P03](../protocols/03-coherent.md) | Y | Output label or phase measurement according to arm |
| [P05 and P05r](../protocols/05-parity.md) | YE | Output and reference |
| [P06a, P06b](../protocols/06-temporal.md) | ABCDEFGH then, for P06b, abcdefgh | Eight addressed receivers, plus the later vacated wires. Each slot uses one challenge byte, high challenge bit assigned to A. |
| [P07](../protocols/07-teleport.md) | AUVFD | Early carrier, two Bell record bits, final receiver, drain |
| [P08](../protocols/08-late-coin.md) | ABUFL | Early carrier, variable coin, reference coin, final carrier, vacated source |
| [P09](../protocols/09-exchange.md), [P11 and P11r](../protocols/11-repeat.md) | MV | Memory and either source or carrier, depending on arm |
| [P10](../protocols/10-probe.md) | MV | Coherent meter and either drain or carrier |
| [P13 and P13r](../series2/protocols/13-split.md) | UV | Two terminal readouts, with the ports specified by the arm |
| [P17](../series2/protocols/17-cycle.md) and [P18](../series2/protocols/18-inversion.md) | ABCXYZDEF | Local operation outputs, setting bits and environmental outputs, each packed low station first |
| [P20 and P20r](../series2/protocols/20-ensemble.md) | ER | Reference outcome, ordinary output. The carrier is never measured. |
| [P21](../series2/protocols/21-reference.md) | ER | Crossed reference and companion bit. |
| [P23](../series2/protocols/23-harmonic.md) | R | One ordinary output, X or Z depending on the arm. |
| [P26](../series2/protocols/26-discrimination.md), [P27](../series2/protocols/27-turn.md) | PMUV | Stored input label and final counter. P26 includes a basis-limited reference. |

[Reproduction steps](../REPRODUCING.md) include an alternative decoder built with only the Python standard library. A matching digest is evidence of record integrity against the index. It cannot certify the provider's physical gate sequence.
