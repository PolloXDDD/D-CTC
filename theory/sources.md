# Research context and priority

These references narrow what can be inferred from hardware data. They are not measurements from our runs. The list is selective. Earlier work already covers several components, so no priority is claimed for a gate family, a delayed-choice protocol or the use of an IBM processor.

## Boundary conditions and nonlinearity

- D. Deutsch (1991), [Quantum mechanics near closed timelike lines](https://doi.org/10.1103/PhysRevD.44.3197). Defines the product-state input and consistency condition used here.
- T. A. Brun, J. Harrington and M. M. Wilde (2009), [Localized closed timelike curves can perfectly distinguish quantum states](https://arxiv.org/abs/0811.1209). The basis for the conditional pure-state test in P03. Our implementation includes an independent phase-fringe control.
- C. H. Bennett et al. (2009), [Can closed timelike curves or nonlinear quantum mechanics improve quantum state discrimination or help solve hard problems?](https://arxiv.org/abs/0908.3023). Explains why nonlinear evolution of a mixture must not be inferred by evolving its labeled components separately. P08 reports two distinct predictions for precisely this reason.
- J. Tolksdorf and R. Verch (online 2017), [The D-CTC condition in quantum field theory](https://arxiv.org/abs/1609.01496), and their [classical statistical analysis](https://doi.org/10.1007/s10701-021-00496-z) (2021). Under specified assumptions ordinary systems can satisfy or arbitrarily closely approximate consistency. The field-theory results depend on hypotheses about states and algebras. Neither paper is a universal theorem excluding future physics.

## Experimental analogues and conditional models

- S. Lloyd et al. (2011), [Closed timelike curves via postselection](https://doi.org/10.1103/PhysRevLett.106.040403). The normalized, successful subensemble in this rule differs from a Deutsch fixed point. P05 derives a bound for ordinary single-copy acceptance filters without applying a filter to any data.
- M. Ringbauer et al. (2014), [Experimental simulation of closed timelike curves](https://doi.org/10.1038/ncomms5145). A useful distinction between a physical apparatus implementing predicted input-output statistics and an independently established return path.
- L. G. Bishop, F. Costa and T. C. Ralph (2025), [Quantum state tomography on closed timelike curves using weak measurements](https://doi.org/10.1088/1361-6382/ada90b). Addresses how state probes interact with consistency prescriptions. P10 includes finite measurement strength explicitly. It does not assume tomography of an existing CTC.
- S. N. Morapakula and K. Ikeda (2026 preprint), [Closed Timelike Curve Decoding on Quantum Hardware](https://arxiv.org/abs/2607.27473). Their abstract separates an explicit replacement map, postselected hardware decoding and a classical-feedback proposal. A replacement map alone is not a route from the future.
- [Forecasts that change the future](https://doi.org/10.21203/rs.3.rs-11790699/v1) (2026 preprint) discusses agreement conditioning on IBM hardware. Its abstract explicitly distinguishes that procedure from Deutsch stationarity.
- A. Sapunov (2026 repository record), [retrosignal](https://doi.org/10.5281/zenodo.24687085). Describes related work on commit-and-reveal and crosstalk controls. We found this record after our P06 run. Our specific test fixes the drand round from the first GitHub push and uses the exact weighted-sign distribution. This is an overlap in methodology, not independent verification of either project's raw data.

## Hardware and public timing

- IBM Quantum, [classical feedforward](https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow) and [dynamic circuit execution](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/execute-dynamic-circuits). The available conditional instructions use earlier measurement outcomes. We did not identify an operation routing a physical output to a prior event.
- IBM Quantum, [Sampler inputs and outputs](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/sampler-input-output) and [workload usage](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time). The published shot data are classified bits. The reported QPU seconds are the final job usage field, not job wall time.
- [Chained drand mainnet parameters](https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce/info) and [round 6723371](https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce/public/6723371). The [verifier](../dctc/beacon.py) checks the BLS signature and digest. The challenge selection uses the GitHub public [repository activity](https://api.github.com/repos/PolloXDDD/D-CTC/activity?activity_type=push&per_page=100), not a local Git author date.

## Additional physical routes

The [practical assessment](practical-links.md) gives source links for fast light, negative conditional excitation times, temporal reflection, holographic teleportation and geometric shortcuts. The second series reproduces published measurements of [electron spins](../series2/reports/14-spins.md), [rotation](../series2/reports/15-rotation.md), [a quantum SWITCH](../series2/reports/16-switch.md) and [a classical time mirror](../series2/reports/19-mirror.md). Their linked sections specify original investigators and the limits of each reduction. Our new three-party rule test uses the classical process in [Baumeler and Wolf](https://arxiv.org/abs/1507.01714), with the [stationary distributions derived separately](../series2/protocols/17-cycle.md).
