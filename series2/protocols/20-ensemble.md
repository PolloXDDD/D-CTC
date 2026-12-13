# P20 · Can a return preserve individual states while breaking their correlations?

**Prospective protocol for two physical processors.** We compare ensembles with identical mean density matrices on the complete input, including a reference. A unitary partial exchange has a unique Deutsch solution at either nonzero strength. This experiment tests one specific interpretation of that boundary on preparations selected before the interaction. We never supply the solution to the device.

## One input operator from two ensembles

Use E for an isolated reference after preparation, R for the ordinary input and C for the putative returning qubit. For each axis a in X,Y,Z let V be H, SH, I respectively. Each circuit has an assigned bit b and one of two input types on ER.

    Product b       |b⟩ ⊗ V|b⟩
    Bell b          (I ⊗ V)(|00⟩ + (−1)^b |11⟩)/√2

Both use CX(E,R). Bell preparation adds H on E before that gate. In either ensemble the average over b has density

    D = ½ Σ_b |b⟩⟨b| ⊗ V|b⟩⟨b|V†.

The seeds on C are the two opposite pure states with Bloch vectors ±(1,1,1)/√3. Neither is an input eigenstate or a maximally mixed state. Each is prepared upstream independently of b and of the input type. The proposed boundary links the end of the exchange back to its beginning, superseding that seed if a full autonomous link exists. C is never directly read. E and R are measured in Z and VZV†, respectively. Write L=Pr(equal)−Pr(unequal) and G=L_product−L_Bell for signed correlations averaged over balanced b, seed and axis.

**Linear prediction.** For each fixed seed, axis, shared operation and readout, averaging probabilities over b is equivalent to applying a common instrument to D. The gap G must vanish for *any* such linear instrument, including one acting jointly on E,R,C. State-independent readout errors also preserve this equality. For a trace-decreasing common instrument the normalized pooled accepted distributions coincide if the acceptance probability is positive. We retain every shot and never condition on success. Knowledge of b or the source label, preparation errors and memory outside the tested registers can invalidate the common-instrument premise. In particular, the compiled full program is available to the controller.

## Alternative boundary rule

Let S swap R and C, and Uθ=cos θ I−i sin θ S. Write c=cos θ and s=sin θ. For reduced state ρ on R, tracing over ER yields

    Φρ(τ) = c² τ + s² ρ + i c s [τ,ρ].

In an eigenbasis of ρ, the diagonal fixed-point equations give τᵢᵢ=ρᵢᵢ if s≠0. The off-diagonal equations multiply τᵢⱼ by s²−ics(ρⱼⱼ−ρᵢᵢ), with positive real part. Thus the unique fixed point is ρ. The reference does not interact with the exchange. For an individually prepared product word the product input ρ⊗ρ is invariant, so its signed correlation remains 1. For a Bell input τ=I/2. Tracing out C after the exchange gives the joint state c²D_bell + s² I/4, where D_bell is the pure prepared Bell density. The commutator term vanishes because I/2 commutes with every block. Its signed correlation is c². The predicted gap is s².

This prediction is **conditional on treating each assigned pure preparation as the physical ordinary input**. Treating the averaged ensemble or an explicit randomization record as part of a single ordinary input to Deutsch's formula gives the same reduced ρ=I/2 for both, and zero gap. See the [mixture ambiguity](https://arxiv.org/abs/0908.3023). Our test does not resolve that choice by definition. Neither a positive gap nor an observed zero would identify a physical trajectory. A positive result would also require independent, blinded isolation of preparation metadata and an independent route test.

| Arm | Physical implementation after preparation | Ordinary L in either ensemble | Per-preparation Deutsch G |
|---|---|---:|---:|
| 0 | Identity | 1 | 0 |
| 1 | Rxx(π/4) Ryy(π/4) Rzz(π/4) | 1/2 | 1/2 |
| 2 | One SWAP | 0 | 1 |
| 3 | Two successive SWAPs | 1 | 0 |
| 4 | Identity, complementary X measurement after undoing V | Use for source control | No return required |

The three commuting rotations equal U at θ=π/4 up to global phase because XX+YY+ZZ=2S−I. The ordinary prediction uses the balanced seeds. The echo and identity arms leave ER unchanged for every fixed point of the net identity. The gap is measured within arm, without subtracting a fitted error model.

## Run plan, checks and decisions

On ibm_kingston use (E,R,C)=(147,148,149), seed 2026121320. On ibm_fez use (143,144,145), seed 2026121360. Per device, cross two ensembles, two b, two seeds, three axes and five arms. Use 12 separately shuffled complete blocks with 32 shots per setting, 46,080 shots over 1,440 circuit instances per device. Check remaining Open Plan usage before each submission, with a 32-second client cap per run. Keep all raw observations. Require CZ counts 1,7,4,7,1 in arms 0 through 4. Check two specified readouts, identical preparations for fixed source settings, identical exchange listings within arm and the same readout for the same basis. No computed returning state, simulation, measurement of C, postselection, mitigation or adaptive early stop.

The **primary** contrast G in arm 2 is measured per device. Flag an effect for follow-up when |G|>0.05 or the two-sided 99% Student interval across the 12 block gaps excludes 0. Report inclusion of 1 separately. Inspect half-exchange, individual axes, identity and echo descriptively, including G_half−G_full/2 and G_full−G_identity. Do not pool the devices. Blocks within one execution window may share drifts.

Use arm 4 to estimate the complementary correlation multiplied by (−1)^b. For the Bell ensemble, the mean of this and arm 0's Z correlation is a Bell fidelity lower bound under trusted preparation and basis changes. Require that bound and the arm 0 product correlation to exceed 0.8, the absolute product phase correlation and the absolute arm 0 gap to be below 0.10 and both echo correlations to exceed 0.65. In arm 2 require the mean R sign aligned to the upstream C seed to exceed 0.35 (ordinary ideal 1/√3). A large return could suppress this last control. Report failures alongside the primary result. No control licenses removing trials.

## Prospective packing amendment after IBM error 1520

The [first submission](../data/p20-kingston/) on ibm_kingston was rejected by the execution service before any shot results were returned. Its 1,440 program items exceeded the reported maximum shot-loop size of 1,000. The [original plan and design](https://github.com/PolloXDDD/D-CTC/commit/1d0ac8dd05f66d5fcba2b666d0d50cf671cbd14f) are preserved. Every submitted listing was verified against the stored input.

Before acquiring any measurements with this protocol, change **both devices** to 8 complete blocks of 120 settings and 48 shots per setting, 960 items per job. The number of shots per setting remains 384 across blocks and each device still has 46,080 shots planned. The order seeds and all circuit definitions, checks, thresholds and primary contrasts remain unchanged. Use the two-sided 99% Student interval across eight blocks (7 degrees of freedom). Fewer blocks give a less precise estimate of block scatter. The revised run labels are p20-kingston-v2 and p20r-fez. This amendment replaces the block and per-setting counts above.
