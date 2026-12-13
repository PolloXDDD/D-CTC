# Reproducing the research

The public archive can be checked without an IBM account. All paths below assume a shell in the repository root. A regular clone retains the historical protocol objects.

```bash
git clone https://github.com/PolloXDDD/D-CTC.git
cd D-CTC
python3.12 -S -m dctc.recount --git
python3.12 -S -m series2.jobs
python3.12 -S -m series2.spins
python3.12 -S -m series2.rotation
python3.12 -S -m series2.optics
```

The first command after cloning verifies the first 14 jobs against their bit files and independently recomputes every primary block estimate using exact fractions. It also checks that the original protocols and P06 early bit file match the corresponding Git objects. Omit `--git` in an archive without history. This decoder checks the beacon digest only. The full suite also verifies the BLS signatures.

## Complete offline analysis after dependency installation

Tested with CPython 3.12.14. The optional second-series package h5py is needed only to reread the original Zenodo HDF5 source, not to use the derived CSV. No simulator or IBM account is needed for replay.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r series2/requirements.txt
python -m pytest -q
python -m dctc.temporal
python -m series2.memory verify
python -m dctc.analyze results/p01-fez
python -m dctc.analyze series2/data/p13-kingston
python -m dctc.analyze series2/data/p17-kingston
python -m dctc.analyze series2/data/p18-kingston
python -m series2.diagnostics
python -m dctc.analyze series2/data/p20r-fez
python -m series2.refaudit
python -m dctc.analyze series2/data/p21-kingston
python -m dctc.analyze series2/data/p23-fez
python -m series2.mirror
python -m dctc.exchange_check
```

The tests read the hardware observations, recompute block contrasts, verify the P06 and P12 signed challenges, check bit order with a second decoder, and reproduce source-data reductions. Numerical comparisons allow roundoff in floating-point summaries. Input bit hashes remain exact. Each one-job analysis writes JSON to standard output. P06 and P12 use their own commands because each pairs a committed record with later data.

Recompute the cross-run tables without modifying any archived files.

```bash
python -m dctc.chronology | cmp - results/jobs.csv
python -m dctc.counts | cmp - results/counts.csv
python -m dctc.counts --second-series | cmp - series2/data/counts.csv
python -m series2.jobs | cmp - results/all-jobs.csv
python -m dctc.sensitivity
```

The chronology uses public activity fields retained at publication. Historical activity can expire from the GitHub API. The test checks ordering relative to IBM's timestamps and is not an independent timestamp authority. The sensitivity table is retrospective. [Results guide](results/README.md) · [second series](series2/data/README.md).

## Download checks for previously published science data

The default paths use only archived files. These extra commands access 4TU, Figshare, IERS, USNO, Zenodo and Springer Nature. The original archives are never run as programs.

```bash
python -m series2.spins --download
python -m series2.rotation --refresh
python -m series2.optics --download
python -m series2.mirror --download
```

The Delft, optical SWITCH and time mirror archives have pinned SHA-256 values. IERS may revise historical values. A mismatch warrants comparing the data versions before drawing a scientific conclusion. Credits, licenses and the exact reductions are given in the [Delft](series2/reports/14-spins.md), [rotation](series2/reports/15-rotation.md), [optical SWITCH](series2/reports/16-switch.md) and [time mirror](series2/reports/19-mirror.md) reports.

## Authorized IBM operations

Only account holders with access to the original jobs can query their private IBM records. Set `DCTC_KEY_FILE` to the absolute path of a private IBM JSON key export **outside** the repository. Restrict the file to its owner. The loader uses the key field in process memory. Do not paste a key in a shell command, track the file, turn on SDK request logging or call account persistence functions. The audit reads existing jobs and checks program listings, every classified bit, timestamps and charged QPU time.

```bash
python -m dctc.audit
python -m dctc.audit --second-series
```

The following example is for an **authorized new physical replication**. The `check` command contacts IBM and compiles on the named physical target without submission. Only `submit` creates a job and consumes the account's hardware allowance. Use a separate working clone for new acquisitions. Choose a unique run label and record all changed layouts, seeds, versions, control thresholds and quota estimates before submission. This client checks for a single identifiable Open Plan, active real backend, and remaining time at least the configured limit. Other plans or different topologies require explicit changes to the acquisition code. No fallback to a simulator is implemented.

```bash
python -m dctc.hardware check p13 --run p13-new-study
python -m dctc.hardware submit p13 --run p13-new-study
python -m dctc.hardware fetch p13 --run p13-new-study
python -m dctc.analyze series2/data/p13-new-study
```

Fetch reuses the stored ID and can be repeated. If a submission is interrupted before an ID is saved, first reconcile the existing tagged jobs with the provider. A second submission could consume time twice. Historical P06b is bound to its original pulse. Replaying those settings would lose the timing test.

## New external challenges

A fresh delayed-choice run needs a new, independently published early record and future rounds. The [P06](protocols/06-temporal.md) and [P12](series2/protocols/12-memory.md) plans specify the timing rules. The acquisition scripts are bound to this project's public activity endpoint. For an independent replication pin a new public repository and document its branch, time source and delay before collection. Use new output names for every run. Never update the archived first observations or substitute a different round.

For P12, `python -m series2.memory acquire p12-new-study` creates an initial record and holds an anonymous mapping open. Publish that initial file in the designated public repository while leaving the process running. Enter the full initial commit hash at the program prompt. It reports the fixed 32-round window. After the last scheduled release, pressing Enter retrieves and verifies those exact pulses, performs the writes, captures readbacks and analyzes the run. If the process or continuity check fails the result is inconclusive. Preserve that attempt. For ordinary replay, use only `verify`.

## Publication files

The Spanish report uses ReportLab with Noto Sans, Noto Serif and DejaVu Sans fonts. On Linux the default font root is `/usr/share/fonts/truetype`. Alternatively set `DCTC_FONT_DIR` to a directory with matching `noto` and `dejavu` subdirectories.

```bash
python -m pip install -r publishing/requirements.txt
python publishing/overview.py
python publishing/report.py
python publishing/check.py
```

## Two independently signed sources in P22

Use the offline replay from an ordinary clone. The first command checks that the public Git object matches the file read today, verifies the signatures on both pulse chains and checks all early and late records. Omit `--git` if no Git history is available. The second command uses the raw response bytes and an independent implementation of the probability calculations.

```bash
python -m series2.packets verify --git
python -m series2.packet_recount
```

For a live comparison of the NIST public verification parameters with the originally referenced certificate, run `python -m series2.sources`. It downloads the public certificate over HTTPS and checks its SHA-512 digest, RSA parameters and validity period.

For a separate new acquisition, first choose a new public destination for `track`, freeze the design and verify the signing parameters applicable to the proposed dates. The acquisition requires Linux Unix-domain sequenced-packet sockets, at least 8,320 available descriptor slots and an uninterrupted interactive process. Run `python -m series2.packets acquire --run p22-new-study`, publish the generated early file, supply the complete public commit ID and wait for the exact last scheduled pulse before continuing. The process keeps the socket endpoints alive while waiting. If a beacon is slow, only the same signed times can be retried. Preserve incomplete trials. The independent recount script refers specifically to the archived first run.

## Locked classical byte updates

No CPU entropy instruction or IBM key is needed for replay. The second command uses only Python's standard library. The other two verify the Git versions, both compressed and expanded data hashes, all native readbacks and the statistical results.

```bash
python -m classical.atomic --git | cmp - classical/data/p24/analysis.json
python -S -m classical.atomic_recount | cmp - classical/data/p24/recount.json
python -m classical.replication --git | cmp - classical/data/replication.json
```

For an independent new acquisition, the [P24 protocol](classical/protocols/24-atomic.md) needs Linux x86-64 with RDSEED, RDTSCP and permission to bind the current process to its own logical CPU. The program does not require administrator access. Use a new run name and document the machine's virtualization status and compiler before measurement. The executable creates a new file and refuses to replace an existing one.

```bash
mkdir -p build
gcc -std=c11 -O2 -mrdseed -Wall -Wextra -Werror classical/atomic.c -o build/atomic
objdump -d build/atomic | grep -E 'rdseed|rdtscp|xadd'
build/atomic build/independent.csv
python -c 'from classical.atomic import analyze; from pathlib import Path; print(analyze(Path("build/independent.csv").read_bytes())["primary"])'
```

Retain every partial file on failure. Record the acquisition times and flags from the command. The CSV row contains the address role, the starting byte, the two early reads, the late choice, the byte returned by the locked addition, both final reads, instruction attempt counts, two time differences in ticks, and the timing failure flag. The hosted files use gzip with no source name or timestamp.

## Photonic order and two-station communication

The first three commands recompute the measured scores, then check the two sets of exact rational certificates without a numerical solver. The fourth downloads Dryad version 448155 and verifies the SHA-256 digest of every original probability table before comparing all 256 normalized-format rows to the local CSV.

```bash
python -S -m causality.photons | cmp - causality/data/p25/scores.json
python -S -m causality.orders
python -S -m causality.relay
python -m causality.photons --download | cmp - causality/data/p25/scores.json
python -m pytest -q tests/test_photons.py
```

The optional commands `python -m causality.orders --solve` and `python -m causality.relay --solve` use SciPy to find bases and derive exact weights. A solver can return different optimal bases with the same certified endpoints. In each weight record [order, f, g, weight], order 12 means station one goes first. Its response is bit x1 of integer f. In order 21 the earlier response is bit x2. The later response is bit 2x1+x2 of g. Bit zero is least significant. Each dual vector uses the normalization constraint first, then output columns 00, 01 and 10 for each input row in increasing binary order. The maximum uses the negative objective. The fourth outcome is fixed by normalization.
