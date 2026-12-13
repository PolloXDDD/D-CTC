# P21 · Does the reference asymmetry follow the stored bit or the detector target?

**Prospective physical diagnostic** of the [P20 reference discrepancy](../reports/20-ensemble.md). P20 on ibm_kingston had an E error of 16.63% for tag 1 versus 1.97% for tag 0, present even without exchange. A reference that fails to retain a known state can attenuate a correlation measurement. This experiment tests what limits the reference. It does not propose a temporal link.

## Crossing the labels

Use (E,R,C)=(147,148,149) on the same processor. Cross all settings below. The word in E during storage is b. The final expected detector target t varies independently. The two settings with b≠t both include a physical X at the end. Their difference is particularly informative because they use that same last gate.

- Prepare the two equal Z bits b on E and R either with independent X operations as needed, or with an X on E if b=1 followed by CX(E,R). Use the same two signed diagonal Bloch seeds on C as in P20.
- Use ordinary gate timing or add 8,192 ticks on all three qubits. The nominal extra time at dt=4 ns is 32.768 µs.
- In route 0 leave the three wires alone. In route 1 apply SWAP(R,C). In route 2 exchange E and R, which have equal ideal logical values. The reference remains at the original site in routes 0 and 1. Route 2 tests the effect of changing which stored bit ends on the E detector.
- Flip E for b≠t. Measure E and R. Keep every shot. Let eᵦₜ be the frequency with measured E different from t.

## Locked contrasts

Average equally over the two copy conditions, seed signs and routes 0,1, and begin with no added wait. Use the signed discrepancy A=e₁₁−e₀₀ to check for a return of the original large asymmetry under the new design. Require the lower endpoint of its 99% interval to exceed 0.05 for a repeat of the original scale. The **primary localization contrast** B=e₁₀−e₀₁ compares the two inverted arms.

- If errors accumulate mainly on physical one before the last inversion, B should be positive. If they follow the final one at the detector, B should be negative. With successful controls and the original scale repeated, use the sign only if the two-sided 99% interval excludes zero. Otherwise report an inconclusive localization.
- The exact main effects for the stored and measured labels are S=(A+B)/2 and D=(A−B)/2. Report both at each wait and the longer minus shorter difference. A simple excitation-loss mechanism during the added interval predicts a positive change in S. The individual settings, copy conditions, route 2, and R sensitivity to t are diagnostics. Error in the last pulse, reset, imperfect preparation, crosstalk and time variation can affect all of them.
- For the short wait, require signed R association with b above 0.80 and 0.60 in routes 0 and 2 respectively, and signed R association with the C seed above 0.35 in route 1. Do not apply fitted readout corrections to the historical P20 data.

Use 8 shuffled complete blocks, 96 settings per block and 48 shots each, 36,864 total shots. Shuffle seed 2026121321. Check for 0 or 1 preparation CZ plus 3 for either exchange, the same compiled prefix at both targets, a final inversion only when required, and correct delay and readout sites. Use two-sided 99% block Student intervals throughout. Cap the client request at 24 QPU seconds and confirm available Open Plan allowance before submitting. This is an independent timing window on the same apparatus, with different gate settings from P20. The original error need not persist.
