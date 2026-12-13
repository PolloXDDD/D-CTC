# P04 · Where does the final-read deficit enter?

This diagnostic is motivated by P02. At p=1 the measured final population was 0.84342 versus a noiseless forward value 0.875. The exploratory split by seed gave 0.9632 (s=0, target 1) and 0.7236 (s=1, target 0.75). Both paths show loss. The present experiment is a prospective follow-up on the same three physical qubits, not independent confirmation of a discovery.

Use the P02 preparation on ibm_kingston, (C,L,R)=(49,38,50), both seeds, both signs and k=0,4. After the source preparations use four arms.

| Arm | Physical action | Intended source read B | Old seed read O |
|---|---|---|---|
| 0 | No exchange | L if s=0, R if s=1 | F |
| 1 | Fixed SWAP selected by seed | F | L if s=0, R if s=1 |
| 2 | Dynamic exchange selected by A, exactly as P02 | F | L if s=0, R if s=1 |
| 3 | Delay every wire by 4096 dt then perform arm 1 | F | L if s=0, R if s=1 |

Never condition on the observed bit A. The same decoding by preparation seed is used even for a misrouted shot. Use 12 complete shuffled blocks (seed 2026121304), 96 shots per setting, 36,864 shots total. Compare B at k=4 averaged over signs and seeds across arms. The ideal undelayed population is 0.875. Primary diagnostic contrast is dynamic minus fixed. Secondary contrasts are fixed minus no exchange and delayed minus fixed. Also compare O at s=1 and the endpoint difference of A in the dynamic arm. Report two-sided 99% block Student intervals. No selection of the largest effect for a significance claim.

A deficit already in arm 0 is consistent with imperfect preparation or readout. Arm 1 adds transport gates and changes the measured port. Arm 2 adds processing latency and possible branch errors. Arm 3 probes susceptibility to additional idle time, without claiming that its delay equals the branch overhead. A downward change with extra time is expected if excitation loss is significant. Calibration T1 values are context, not a shot-resolved noise model. Nonzero contrasts cannot uniquely distinguish individual error mechanisms.
