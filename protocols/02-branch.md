# P02 · A biased conditional exchange

Recorded before submission. P01 tested a replacement map. This test uses a state-dependent transition whose stationary population is nonlinear in a single source population. It asks whether a hypothetical return acts when forward feedforward is also present.

## Physical circuit and predictions

Choose a nuisance seed s for C. Measure C in Z into A and put a barrier across all wires. Prepare independent sources L and R with one-populations p=k/4 and 3/4, respectively. Use both signs of the RY angle of L for every k from 0 through 4. A physical conditional instruction exchanges C with L when A=0 and with R when A=1. Then read F on C and both sources. No output is fed to the next shot.

For an input one-population x at the first read, the final population is

    f_p(x) = (1−x)p + (3/4)x.

The proposed physical link joins the output after the exchange to the point before A, across the nuisance preparation. It would require x=f_p(x), or x*(p)=p/(p+1/4). This is unique even at the endpoints. At the density-matrix level the returning state before the read must be (1−x*)ρ_L + x*ρ_R. The projective measurement removes input off-diagonals from the population dynamics. The equation follows from the channel including its measurement and control records, which can equivalently be dilated into ancillas. No external process solves it on the device. The derivative in x has magnitude at most 3/4, so repeated forward application with fresh inputs could converge to the same population. That would be an ordinary feedback explanation. Here there is exactly one conditional exchange per shot.

Forward prediction for an ideal device is A=s and P(F=1|s)=f_p(s). Balancing the seeds gives E[A]=1/2 and E[F]=p/2+3/8. In particular, at p=1/4 the two ordinary marginals agree exactly despite the absence of closure. This is a planned counterexample to a fixed-point-only criterion.

## Preregistered readout

Use ibm_kingston (C,L,R)=(49,38,50), 12 complete randomized blocks of 2×5×2 conditions, seed 2026121302, 128 shots per PUB, total 30,720. Check the two conditional SWAP branches and common early prefix at each s. No mitigation, iteration or postselection.

Let m_k be the fraction of ones in A at k, averaged equally over the seeds and signs. Primary contrast D=m_1−0.75m_0−0.25m_4. Ideal physical return gives 0.30, forward circuitry 0. Report the same contrast on F, A at k=4 minus k=0, signed seed agreement and the two branch endpoint changes in F. Use two-sided 99% Student intervals on complete-block estimates. Flag a primary interval excluding zero or |D|>0.05. Check that the final endpoint change exceeds 0.8 at s=0 and has magnitude below 0.1 at s=1. Report the full curves and differences including failed controls.

The settings are not secret from the computer. Sign balancing removes nominal coherences from ensemble averages but does not guarantee calibrated states or eliminate side channels. An unexpected response could indicate setting-dependent preparation, branching errors, drift, a controller artifact or hidden copies of a setting. Also, iterating f_p or sampling conditional on acceptance can create nonlinear curves. A deviation would require independent attribution.
