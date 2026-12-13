# P15 · Does the Sagnac time difference close a physical trajectory?

**Measurements from an existing ring laser, plus a separate calculation using Earth orientation data.** No new laser or equatorial guide was constructed. The distinction matters because a frequency difference is not a signed round-trip time.

## Laboratory record

We used all 1,064 three-hour rows in the measurement/model file of K. U. Schreiber, J. Kodet, U. Hugentobler, T. Klügel and J.-P. R. Wells, [Variations of the Earth’s rotation rate measured with a ring laser interferometre](https://doi.org/10.6084/m9.figshare.23684520.v1), [associated article](https://doi.org/10.1038/s41566-023-01286-x). The [unmodified source table](../data/p15-rotation/Measurement_Model.txt) is reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The following numerical summaries are our derivations.

The table gives offsets from 460.868544 Hz. Adding the offset back gives an observed Sagnac beat frequency from 460.868237 to 460.868726 Hz. The root mean square difference between the measured and tabulated model frequencies is 6.444 microhertz. The Pearson correlation is 0.99868. The model is supplied with the data, so this is a descriptive check rather than independent validation. A ring interferometer can accumulate phase over many passes. The frequency archive cannot determine whether a new message arrived before it was generated. In particular 1/(beat frequency) is not the transit time of a pulse.

## How large is the time difference?

We extracted the 134 daily length-of-day values bracketing these observations, MJD 59819–59952, from the [USNO file](https://maia.usno.navy.mil/ser7/finals2000A.all) and the [IERS copy](https://datacenter.iers.org/data/9/finals2000A.all). The [columns](https://maia.usno.navy.mil/ser7/readme.finals2000A) were identical across the two hosts. They provide the same series. We used the observed I flags rather than forecasts. Length-of-day excess ranged from −0.9079 to +1.0208 ms. Data credit to IERS, Earth Orientation Parameters Centre and Rapid Service/Prediction Center. [Extract](../data/p15-rotation/earth.csv) · [IERS constants](https://hpiers.obspm.fr/eop-pc/models/constants.html).

Use a deliberately large idealized circular vacuum guide around the equator. In a nonrotating frame the detector moves at v=ΩR. Set R=6,378,136.6 m and Ω=7.2921151467064×10⁻⁵/(1+LOD/86400000) rad/s, where LOD is the excess in milliseconds. The pulses complete a relative turn in times

    T_long  = 2πR/(c−v)
    T_short = 2πR/(c+v)
    ΔT      = 4πΩR²/(c²−v²)
    ΔT/(T_long + T_short) = v/c .

For all 134 days the shorter time is approximately 0.13367565 s, the longer 0.13367607 s, and the difference approximately 414.77 ns. The ratio is about 0.0000015514. Both arrivals follow emission. The detector's own clock multiplies both durations by the same positive factor √(1−v²/c²) in this model. Real atmospheric paths, dispersion and gravity would require additional modeling. Quoted digits are calculation precision, not achieved clock accuracy. This is a scale comparison using actual rotation data, not a measurement of equatorial transit.

## Could a different metric change that?

In flat spacetime in rotating coordinates the circular part is

    ds² = −c²dt² + R²(dφ + Ωdt)² .

Even if a coordinate coefficient changes sign, the covector dt has negative squared norm −1/c². A global time remains. At fixed t, going around the ring gives positive squared length. A synchronization offset cannot reverse the order of cause and effect at a single physical detector.

One alternative boundary worth distinguishing is the toy cylindrical metric

    ds² = −(c dt + a dφ)² + R² dφ²,    (t,φ) identified with (t,φ+2π) .

At fixed t the tangent to the circle becomes timelike if |a|>R. It is then future directed in one orientation relative to ∂t. The two future-directed null branches would give signed coordinate return intervals 2π(R±a)/c for a stationary observer. A branch crossing zero is an operationally different prediction from a small Sagnac shift. A local time redefinition cannot be assumed single-valued around this circle. The global identification is an extra physical assumption. We have no evidence that a rotating optical ring produces it, no source for the necessary geometry, and no derivation of a Deutsch state rule from it. Inferring a from a beat note alone would be invalid.

To test an actual candidate, independently modulate each propagation direction with previously unavailable data and log its first decodable information on the same isolated clock used for emission. Preserve all no-detection events. Measure the full impulse response and rule out stored energy and pulse reshaping. A known periodic phase cannot substitute for that test.

Reproduce the [summary](../data/p15-rotation/analysis.json) with `python -m series2.rotation`. Use `--refresh` to compare the online sources to the archived observations.
