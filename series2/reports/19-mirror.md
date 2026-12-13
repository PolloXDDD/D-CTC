# P19 · A time mirror changes the order of peaks

**Reanalysis of a classical laboratory experiment by Moussa and colleagues.** A switched transmission line produced a real temporal reflection. The larger incident peak came second and the larger reflected peak came first. Both reflected peaks came later on the same oscilloscope channel. Two initially suspicious dips in other records repeat at the control period.

## Scope and provenance

H. Moussa, G. Xu, S. Yin, E. Galiffi, Y. Ra’di and A. Alù, [Observation of temporal reflection and broadband frequency translation at photonic time interfaces](https://doi.org/10.1038/s41567-023-01975-y), Nature Physics (2023). The authors describe the instrumentation and periodic switch leakage in [Supplementary Information](https://static-content.springer.com/esm/art%3A10.1038%2Fs41567-023-01975-y/MediaObjects/41567_2023_1975_MOESM1_ESM.pdf), sections S2, S3 and S12. We downloaded the [publisher’s source archive](https://static-content.springer.com/esm/art%3A10.1038%2Fs41567-023-01975-y/MediaObjects/41567_2023_1975_MOESM2_ESM.zip) twice. Its SHA-256 was 8b7f87b56a019870270f612bce00d0f15d45a163130982988456a0442ed79968 both times.

We read time and voltage on **channel 1 only**, the same port for the source and reflection. The four Tektronix DPO4104 records are the double pulse of Fig. 1f and the three time slabs of Fig. 3c,d. Each has 100,000 samples at 0.2 ns spacing. They are averaged records. They cannot be counted as 400,000 independent trials. The files of simulated curves in the archive were never used. The original data remain with their publisher. This repository contains our derived peak measurements and diagnostics.

## Procedure and anomaly

This analysis was designed after viewing the data. A negative voltage by itself says nothing about time order. We located the two largest negative peaks and the one or two largest positive input peaks with minimum spacing 10 ns between peaks of the same polarity. The search includes **all available prehistory** and stops at +500 ns, before a delayed copy of the input can appear under the 1 µs subtraction. We used the oscilloscope time axis as supplied. No shift chosen from the answer was applied to align an echo with a later time.

| Record | Two deepest raw minima, ns | Raw pre-pulse minimum, mV | Same phase in nine pre-pulse cycles, mV |
|---|---|---:|---:|
| Single interface | 46.8, 66.8 | −12.22 | −12.22 to −11.61 |
| Slab 15 | **−6,943.2**, 76.4 | −12.625 | −12.625 to −11.81 |
| Slab 25 | 65.6, 75.6 | −10.14 | −10.14 to −9.69 |
| Slab 35 | **−7,921.4**, 84.8 | −9.05 | −9.05 to −7.91 |

The early minima in the 15 and 35 records occurred at phases 56.8 and 78.6 ns modulo 1,000 ns. Similar negative features occur at those phases across the pre-pulse baseline. For samples earlier than −30 ns, the lag-1,000 ns correlation ranged from 0.99089 to 0.99437. Moving the lag to 950 or 1,050 ns reduced the magnitude below 0.32. The root mean square difference rose more than tenfold in every displaced control. This supports periodic contamination.

We followed S12 by subtracting an earlier cycle, V(t)−V(t−1 µs). This calculation never reads a later voltage, and never wraps the trace around. The first cycle has no predecessor. We also repeated the subtraction with lags 2 through 9 µs and kept the raw extrema. A genuinely periodic physical component would be suppressed as well, so subtraction alone would be insufficient evidence. These are sensitivity checks on the same record.

| Record | Positive input peaks, ns | Negative peaks, ns | First negative minus last positive, ns | Range across nine lags, ns |
|---|---|---|---:|---:|
| Single interface | 2.8, 15.6 | 46.8, 67.0 | 31.2 | 31.0 to 31.4 |
| Slab 15 | 3.0 | 76.0, 100.8 | 73.0 | 72.6 to 73.4 |
| Slab 25 | 2.8 | 78.4, 110.4 | 75.6 | 75.4 to 76.4 |
| Slab 35 | 2.4 | 89.6, 135.0 | 87.2 | 86.8 to 87.2 |

At 1 µs, the largest absolute pre-pulse residual about its median was at most 1.50 mV. The maximum across all nine lags and all four traces was 1.625 mV to the quoted precision. Both later negative peaks exceeded 16 mV in magnitude in every corrected trace. For the single interface the input pair was +168.13 then +330.03 mV. The echo pair was −33.86 then −18.92 mV. This reversal in amplitude ordering survived all nine lags and the raw analysis. Voltages are port readings with no impedance correction. The slab numbers label control settings and do not establish actual switching durations.

## Why a negative slope still gives a positive wait

For a uniform switch at time s, let a feature enter the line at u before the switch. In a nondispersive model with positive speed magnitudes v₁ and v₂, its distance at the switch is v₁(s−u). An inverted path back to the source yields

    r(u) = s + (v₁/v₂)(s−u)
    dr/du = −v₁/v₂
    r(u)−u = (1+v₁/v₂)(s−u) > 0.

The negative slope reverses order. Each feature still reaches the detector after it entered. The calculation assumes the feature was inside the line, an ideal spatially uniform switch and no dispersion. The measured peak gaps are descriptive. Treating a peak as the arrival of new information, or as a calibrated propagation front, would not be justified. The four records contain no independently chosen message with single-shot time tags. They cannot bound a hidden effect on arbitrary messages or prove a physical loop. The [proposed intervention](../../theory/next-experiment.md) would require an independent source, irreversible early records and a matched interruption of the candidate path.

[Analysis program](../mirror.py) · [all extrema and lag controls](../data/p19-mirror/measurements.json) · [summary](../data/p19-mirror/analysis.json). Run `python -m series2.mirror` offline or `python -m series2.mirror --download` to verify the publisher's archive and recalculate every measurement.
