# Second-series data dictionary

The [first-series directory](../../results/) holds a separate archive. The [combined IBM index](../../results/all-jobs.csv) includes both, with one row per completed job. A classical experiment, a retrospective reanalysis and a laboratory data source are never counted as IBM shots.

## New observations

- **P12** has one process and one anonymous memory map. In [early.json](p12-first/early.json), each byte has two measured durations in nanoseconds. Its value equals one when the second time is longer. Adjacent bytes form one left/right pair. [push.json](p12-first/push.json) identifies the publication event. The signed pulse sequence determines two bits per pair, the route then the payload. The first bit of each byte is its most significant. Late records retain both the entire prewrite snapshot and every readback. An ID for a physical memory cell cannot be recovered from these data.
- **P13 and P13r** use [the original provider record format](../../results/README.md). Register U is the low bit and V the high bit. The four arms read E,F or C,F or C,E or C,F respectively. The last two arms have just one splitter each. The signed Pauli axis is encoded by preparation s with basis Z for 0 and 1, X for 2 and 3, Y for 4 and 5. Even is positive. Readout a=0,1,2 selects X,Y,Z. [counts.csv](counts.csv) covers all 428,544 successful second-series shots.
- **P17, P18 and P18r** use nine recorded bits. ABC gives the three outputs O, XYZ gives the setting bits and DEF gives the last environmental outputs F. For each group the low bit is station A. In P17 use the assigned settings for the primary contrast. P18 uses three independent program settings for the temporary coding, added delay and last inversion. See the [wiring table](../protocols/17-cycle.md) and [inversion protocol](../protocols/18-inversion.md).
- **P20 and P20r** store E as the low bit and R as the high bit. The 120 unique circuits share identical exchange gates for each arm. The [failed first packing](p20-kingston/failure.json) has no shot file. [P20](p20-kingston-v2/) is the successful revised run. [P20r](p20r-fez/) used a different processor.
- **P21** reads E as the low bit and R as the high bit. There are two storage labels and two independent values expected at the E detector. The additional waiting time is 8,192 clock ticks. [Route definitions](../protocols/21-reference.md).
- **P22** uses [early rows](p22-first/early.json) of the form [word, four elapsed times in ns]. [Late rows](p22-first/late.json) contain the queued word, route, mask, computed response, received byte in hexadecimal, read on the shut path and elapsed delivery time in ns. An empty hex string is end of stream. The [NIST public verification parameters](nist-signature.json) are derived from a public randomness beacon certificate. [Timing and signatures](../reports/22-packets.md).
- **P23** records just the R sign, mapping 0 to +1 and 1 to −1. The angle index k runs from 0 to 7. Arm 0 reads X, arm 1 reads Z and arm 2 reads X after undoing the exchange. [Fourier contrasts](../protocols/23-harmonic.md).

## External observations

- [P14](p14-spins/) preserves counts grouped by published experiment, detector epoch, herald sign, local settings and two outcomes, before local sign alignment. Reacquire the underlying archives as described in the [spin report](../reports/14-spins.md).
- [P15](p15-rotation/) holds an unaltered tab-separated optical table from Schreiber and colleagues, a three-column extract from IERS and the separate analytic calculation. [Source credit and terms](../reports/15-rotation.md).
- [P16](p16-switch/) holds integrated detector values from Strömberg and colleagues, aggregated over the two polarization outcomes within each port. The columns include dark fields as supplied. [Source credit, terms and calibration](../reports/16-switch.md).
- [P19](p19-mirror/) gives times in nanoseconds and amplitudes in millivolts for the uncorrected and background-subtracted extrema at the same port. The number of cycles back is zero for raw data. [Source and processing](../reports/19-mirror.md).

[activity.json](activity.json) contains only public push timestamp, commit, branch and numeric event ID for the early second-series milestones. It is an observational record of the GitHub service, subject to the provider's clock and retention limits.
