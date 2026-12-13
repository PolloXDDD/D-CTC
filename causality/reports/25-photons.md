# P25 · A four-party inequality and a two-way communication test

**Reanalysis of measurements by Qu, Lin, Xiao, Zhan and Xue.** We verified 16 measurement tables from their photonic quantum SWITCH, where the order of two operations is coherently controlled. Their full correlations reproduce the reported violation. For the two internal stations, we found an exact explanation of the reduced probabilities using only one direction of communication per trial. The two observations concern different data and assumptions.

[Plan](../protocols/25-photons.md) · [Science Advances paper](https://doi.org/10.1126/sciadv.aee9271) · [CC0 Dryad data](https://doi.org/10.5061/dryad.8kprr4z24) · [all 256 probabilities and errors](../data/p25/photons.csv) · [results](../data/p25/scores.json).

## Reconstructing the observation

Read each file as conditional probabilities for a1,a2,b,c at x1,x2,y,z. We retained every entry. The original decimal row sums ranged from 0.99993 to 1.00009. We used uniform input weights and recomputed the four-party statistic before and after normalizing each row. The [VBC inequality](https://arxiv.org/abs/2208.00719) assumes definite order, the relevant relativistic restrictions on influence, and free interventions. The bound under the joint assumptions is 1.75.

| Term | Direct decimal sum | With normalized rows | Qu et al., reported |
|---|---:|---:|---:|
| b=0 and a2=x1 given y=0 | 0.484631 | 0.484630 | 0.4846 ± 0.0022 |
| b=1 and a1=x2 given y=0 | 0.489538 | 0.489536 | 0.4895 ± 0.0022 |
| b XOR c=yz given x1=x2=0 | 0.834785 | 0.834798 | 0.8348 ± 0.0023 |
| **Total** | **1.808954** | **1.808964** | **1.8090 ± 0.0024** |

The authors report a 24-standard-deviation excess and discuss fair sampling, laboratory access and spacetime limitations. We independently reproduced the central values. The archive contains no complete trial timestamps, counts, covariance matrix or records of every emitted photon from which to redo that uncertainty calculation. A second team, [Guo et al.](https://doi.org/10.1126/sciadv.aee2912), reported 0.490 + 0.492 + 0.825 = 1.807 ± 0.010 in a different experiment. These three published numbers alone do not fix the two-station table. We used only the Qu data for the calculations below.

## Can both stations copy the other's fresh input?

Ignore both external outputs without filtering any measurement and average the four external settings uniformly. On the resulting two-station table, the first station guessed the other input with probability **73.622%**, the second with **73.528%**. They were both correct in **48.566%**. A perfect bidirectional link would give 100%. In any ordinary model that chooses a direction of communication independently of the two fresh settings, the earlier station is guessing a fair input. Both successes together cannot occur more than half the time. At fixed external settings 00, 01, 10 and 11 the joint scores were 48.300%, 48.796%, 48.786% and 48.380%.

| x1 x2 | a1 a2 = 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| 00 | **0.957508** | 0.013900 | 0.014040 | 0.014552 |
| 01 | 0.488902 | 0.011226 | **0.489710** | 0.010162 |
| 10 | 0.486908 | **0.484285** | 0.016295 | 0.012512 |
| 11 | 0.014552 | 0.483030 | 0.491287 | **0.011131** |

The bold diagonal with exchanged indices gives the four contributions to joint success. This test is motivated by a [causal guessing inequality](https://arxiv.org/abs/1508.01704). An indefinite order need not provide a communication link to an earlier event. Nor would every conceivable closed trajectory provide these two particular guesses.

## An exact explanation for every cell of the reduced table

The [certificates](../data/p25/certificates.json) encode 13 positive weights per endpoint. Each selects an order and two deterministic response rules from the 128 possibilities specified in the [plan](../protocols/25-photons.md). The earlier party sees only its own input. The later one can receive a forward message about the earlier setting. This is a mathematical decomposition of the measured marginal. It does not claim that the optical apparatus physically chose such a table.

Let w be the weight of station 1 before station 2. Changing x1 while holding x2 fixed can change the probability that a2=0 by at most w. The reverse contrast is bounded by 1−w. Maximizing these two absolute changes over the held input gives the two constraints w≥0.4727724 and 1−w≥0.4736114. We certify that both endpoints can actually be attained, so the full interval is feasible by convexity. It includes **exactly equal order weights**.

| External inputs | Minimum w | Maximum w |
|---|---:|---:|
| Uniform average | 0.472772 | 0.526389 |
| 00 | 0.478317 | 0.529387 |
| 01 | 0.469185 | 0.517364 |
| 10 | 0.476547 | 0.523489 |
| 11 | 0.468686 | 0.525795 |

We solved linear programs to locate candidate strategies, then solved for their weights exactly over fractions. A separate check reconstructs every probability, verifies all 128 dual inequalities at either endpoint, and verifies zero duality gap using rational arithmetic. The different fixed-setting tables were tested separately. The explanations need not be compatible with a single model for all four parties satisfying the relativistic restrictions. They cannot overturn the four-party result.

## Sensitivity and an identifiability limit

As planned, allow each probability to move within a box of K quoted marginal standard deviations subject to nonnegativity and exact row normalization. Filling each row's probability mass in order of statistic coefficient gives exact extrema. At K=1 the joint score can range from 0.47647 to 0.49485. At K=2 the range reaches 0.50403. Even at K=3 the minimum VBC total is 1.76116. These are adversarial perturbations, with **no simultaneous confidence interpretation**. Our exact decomposition applies to the normalized point estimates.

A further calculation **after seeing the table** demonstrates what remains unresolved. Write the measured two-station distribution Q as a mixture of a perfect both-way copier T and an otherwise ordinary causal distribution C, with setting-independent weight λ on T. For each input, the corresponding bold entry is at least λ. For the average table, x1=x2=1 limits λ to 0.011131. Subtract that exact multiple of T from Q and renormalize. The [remaining probabilities](../data/p25/relay.json) still admit a certified one-direction-per-run explanation. Hence every λ from zero to that algebraic ceiling is compatible with this particular mixture on the point estimates. The data require **zero** perfect copier weight. This calculation is neither a detection nor a statistical upper confidence limit. It illustrates why marginal agreement cannot identify a microscopic route.

[Reduction](../photons.py) · [certifier](../orders.py) · [mixture check](../relay.py) · [replay](../../REPRODUCING.md#photonic-order-and-two-station-communication).
