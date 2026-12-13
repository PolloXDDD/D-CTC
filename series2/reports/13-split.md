# P13 · Two symmetric probes resolve an entrance–exit mismatch

**New processor observations** under a [protocol published before both jobs](../protocols/13-split.md). The carrier was never directly measured in the primary arm. Each emitted pair was read in a common X, Y or Z basis after the interaction. The three readout settings have the same compiled interaction in each input condition. A terminal measurement of C was separately included in the symmetry control.

| Physical run | Primary W | Two-sided 99% block interval | QPU time |
|---|---:|---:|---:|
| [ibm_kingston](../data/p13-kingston/) · [dcf4u2namn1s73asdc4g](https://quantum.cloud.ibm.com/jobs/dcf4u2namn1s73asdc4g) | −0.499936 | [−0.587012, −0.412860] | 19 s |
| [ibm_fez](../data/p13r-fez/) · [dcf4u75orb1c738un310](https://quantum.cloud.ibm.com/jobs/dcf4u75orb1c738un310) | −0.474139 | [−0.516999, −0.431280] | 18 s |
| Ordinary ideal prediction | −0.5 | | |
| Necessary ideal closure value | 0 | | |

Each run returned 57,600 shots from 720 circuit instances, 12 complete blocks and 60 settings per block. Both runs passed the predefined checks. In both, the 99% interval for W includes the ordinary value and excludes zero. The discrepancy persists across both physical processors, which use the same vendor and compilation tools.

## Why all three axes matter

If the same state entered and exited, symmetric probes with the specified response would require E=D(F). Here D contracts X and Y by 1/√2 and maps Z to (1+Z)/2. This follows from the two output marginals of the excitation splitter, independently of the drive between them. The table gives the measured difference E−D(F), averaged over the initial setting and rotation sign. X and Y are first aligned by multiplying by the rotation sign. W is the sum of the last two rows.

| Residual | ibm_kingston | ibm_fez | Forward | Full return |
|---|---:|---:|---:|---:|
| Signed X | −0.02045 | +0.02944 | 0 | 0 |
| Signed Y | −0.23093 | −0.24601 | −0.25 | 0 |
| Z | −0.26901 | −0.22813 | −0.25 | 0 |

X on its own cannot discriminate these predictions. Y and Z point in the same direction and are individually resolved. The full per-setting results and each block are available for [kingston](../data/p13-kingston/analysis.json) and [fez](../data/p13r-fez/analysis.json).

## Controls and limitations

| Control | ibm_kingston | ibm_fez |
|---|---:|---:|
| Isolated E splitter, Bell fidelity estimate | 0.96406 | 0.95260 |
| Isolated F splitter, Bell fidelity estimate | 0.96927 | 0.95833 |
| Largest absolute isolated component error | 0.09375 | 0.08958 |
| Largest C vs F difference in direct arm | 0.06042 | 0.07917 |
| Signed F response drop in direct arm | 0.65208 | 0.68125 |

With ideal probes, the interval endpoints imply lower limits on the mean trace distance between the entrance and exit of 0.23836 and 0.24900 respectively. If each component may have systematic error ε relative to the probe equations, these conditional bounds reduce by (2.5+1/√2)ε/√3 until zero. They vanish at ε=0.12873 and ε=0.13448. The calibration maxima are themselves noisy estimates at selected inputs. They do not establish a uniform bound across the unknown states or a device-independent trace distance.

Each QPU execution produced one provider timing window. The estimates quantify within-window variation and do not rule out common drift. A vanishing W would still leave the other components, the joint reference behavior, the physical route and its intervention tests to verify. These data give no evidence for the proposed autonomous wire closure.

Both sets of submitted programs and shots were retrieved again using the IBM Runtime API. The listings matched all 1,440 entries, and the bit files matched byte for byte. The first fez receipt was captured with zero usage while processing was pending. Its [final audit](../data/p13r-fez/audit.json) records 18 seconds. Recompute without account access using the two commands below.

```bash
python -m dctc.analyze series2/data/p13-kingston
python -m dctc.analyze series2/data/p13r-fez
```
