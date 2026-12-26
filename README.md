# Replication package: missed positives and tabular foundation models

This folder holds the code and the raw results for a study of how much "missed positives" (real positives recorded as negatives) hurt tabular foundation models (TabPFN v2, TabICLv2) with LightGBM as a reference. It contains:

- the code that produced every result,
- the raw result files (`results/`),
- the tables and figures built from them (`outputs/`, `results_tables.md`).

Contents: [Setup](#1-setup) · [Regenerate tables and figures (no GPU)](#2-regenerate-the-tables-and-figures-minutes-no-gpu) · [Re-run the experiments](#3-re-run-the-experiments-hours-gpu) · [Folder map](#4-folder-map) · [Result file format](#5-result-file-format) · [Notes](#6-notes-on-how-the-results-were-produced) · [Troubleshooting](#7-troubleshooting)

## 1. Setup

You need Python 3.11 (3.11.9 was used). All commands were run on Windows 11 only; the Linux and macOS lines are the equivalent commands and are untested. The experiments used an NVIDIA RTX 3050 6 GB laptop GPU, 16 GB RAM and Windows 11. Regenerating tables and figures needs no GPU.

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128   # use the CUDA build that matches your driver; CPU-only torch also works for step 2
pip install -r requirements.txt
pip install --no-deps keel-ds==0.2.5
```

**Linux or macOS**
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install torch==2.11.0                      # add --index-url https://download.pytorch.org/whl/cu128 for a CUDA build
pip install -r requirements.txt
pip install --no-deps keel-ds==0.2.5           # --no-deps because keel-ds tries to build an old numpy
```

Check it worked: `python -c "import tabpfn, tabicl, lightgbm, keel_ds; print('ok')"`.

The first run downloads the TabPFN v2 weights (29 MB) into this folder. TabICLv2 weights download from Hugging Face on first use. See `DATA.md` for all data sources.

## 2. Regenerate the tables and figures (minutes, no GPU)

The raw results are included, so you can rebuild every table and figure without re-running any model. Run these from this folder:

```
python src/make_tables_figures.py         # all result tables and both figures -> outputs/
python src/tex_tables_to_md.py   # the same tables as Markdown -> results_tables.md
python src/stats.py tabpfn f1    # printed tables and statistical tests (also try: lgbm f1, tabicl f1, tabpfn ap)
```

`src/make_tables_figures.py` imports `pilot.py`, which downloads the TabPFN weights on first use if they are missing, and reads the KEEL datasets from `keel-ds` for the dataset table. Expect one network download the first time.

Expected output: `outputs/tables/` (eight `.tex` table fragments plus `repair_vs_cutoff.csv`), `outputs/figs/` (`harm.pdf`, `recover.pdf`) and a refreshed `results_tables.md`. Regenerating on the original files gives byte-identical tables. `results_tables.md` is the easiest place to read the results.

To see the pilot results: `python analyse.py`.

## 3. Re-run the experiments (hours, GPU)

**Important:** the runners append to `results/*.jsonl` and skip units that are already complete, so with the included results they will do nothing. To run from scratch, move the old results aside first:

```
mv results results_original        # PowerShell: Rename-Item results results_original
mkdir results
```

Then run the steps below from this folder, with the environment activated. All commands are collected in `run_all.sh` (bash) and `run_all.ps1` (PowerShell). Times were observed on the laptop GPU above.

| Step | Command | Time | Writes |
|---|---|---|---|
| 0. Quick check | `python pilot.py 1 2` | about 2 min | `results_new.jsonl` (checks the setup only) |
| 1. Main grid: TabPFN v2 + LightGBM, 23 datasets x 5 seeds x 3 patterns x 4 rates | `python src/run.py 0 2 5` and `python src/run.py 1 2 5`, in two terminals | about 3.5 h | `results/grid_w0.jsonl`, `results/grid_w1.jsonl` |
| 2. TabICLv2 grid (random and hard, 40% and 60%) | `TABICL=1 python src/run.py 0 2 5` and `... 1 2 5` | about 1.5 h | `results/tabicl_w0.jsonl`, `results/tabicl_w1.jsonl` |
| 3. CIC-UNSW-NB15 application | `python src/unsw_summary.py`, then `UNSW=1 python src/run.py 0 1 5` | about 80 min | `results/unsw_w0.jsonl` |
| 4. NHANES real missed positives | `python src/nhanes.py 20` | about 40 min | `results/nhanes.jsonl` |
| 5. Tables and figures | see section 2 | minutes | `outputs/`, `results_tables.md` |

In PowerShell, set the switches as environment variables: `$env:TABICL="1"; python src/run.py 0 2 5` and `$env:UNSW="1"; python src/run.py 0 1 5` (clear them afterwards with `Remove-Item Env:TABICL`).

The arguments of `src/run.py` are `WORKER NUMBER_OF_WORKERS SEEDS`. Use two workers only if the GPU has enough memory; start with one if you are unsure. If a run stops, start the same command again: it resumes. Step 3 needs the UNSW files in `dataset/` (see `DATA.md`). Steps 3 and 4 use one worker.

Quick sanity check after a run: `python src/stats.py tabpfn f1` should print a table of mean F1 per method over the 15 held-out units.

## 4. Folder map

| Path | Contents |
|---|---|
| `pilot.py`, `analyse.py`, `datasets.txt`, `results_pilot.jsonl` | The original pilot. `pilot.py` also provides the helpers the other scripts import. |
| `src/run.py` | Resumable grid runner. Default: TabPFN v2 + LightGBM. `TABICL=1`: TabICLv2 grid. `UNSW=1`: intrusion application. |
| `src/nhanes.py` | NHANES experiment. The check that blocks lab and diabetes-question variables is in `load()`. |
| `src/stats.py` | Tables and Wilcoxon/Holm tests from `results/`. Dev datasets are excluded. |
| `src/make_tables_figures.py` | Builds all result tables and both figures into `outputs/`. |
| `src/tex_tables_to_md.py` | Writes `results_tables.md` from `outputs/tables/`. |
| `src/unsw_summary.py` | Prints the CIC-UNSW-NB15 cleaning counts. |
| `results/` | Raw results, one JSON line per result, plus `logs/` from the original runs. |
| `outputs/` | Generated tables (`tables/`) and figures (`figs/`). |
| `results_tables.md` | All eight tables in Markdown. |
| `nhanes/` | The ten public NHANES `.xpt` files (22 MB). |
| `CHECKSUMS.sha256` | SHA-256 of every raw result file. Verify with `sha256sum -c CHECKSUMS.sha256` (Git Bash) or compare `Get-FileHash`. |
| `requirements.txt`, `DATA.md`, `run_all.sh`, `run_all.ps1` | Environment, data sources, command lists. |

### Which script makes which result

| Result | Script | Input | Output |
|---|---|---|---|
| Table I (clean reference), II (harm), III (strategies), IV (repair vs cut-off), VIII (full grid), Figures 1 and 2 | `src/make_tables_figures.py` | `results/grid_w*.jsonl`, `results/tabicl_w*.jsonl` | `outputs/tables/{clean,harm,recover,repair_vs_cutoff,fullgrid}.tex`, `outputs/figs/*.pdf` |
| Table V (NHANES) | `src/make_tables_figures.py` | `results/nhanes.jsonl` | `outputs/tables/nhanes.tex` |
| Table VI (UNSW) | `src/make_tables_figures.py` | `results/unsw_w0.jsonl` | `outputs/tables/unsw.tex` |
| Table VII (dataset list) | `src/make_tables_figures.py` | `datasets.txt`, `keel-ds` | `outputs/tables/datasets.tex` |
| Repair quality on NHANES (relabels 248 to 302 rows, 6.6 to 7.1% real, 43 to 49% found) | `src/make_tables_figures.py` | `results/nhanes.jsonl` | printed in the console |
| NHANES counts (7,997 people, 1,420 and 1,647 positives, 227 missed) | `python src/nhanes.py 0` | `nhanes/*.xpt` | console |
| UNSW counts (447,915 flows, 305,758 after cleaning, 67 features, 26.4% positives) | `src/unsw_summary.py` | `dataset/*.csv` | console |
| Holm-adjusted p of 0.2216 and 0.0549 over the 36 TabPFN tests | `src/stats.py tabpfn f1` | `results/grid_w*.jsonl` | console ("Holm over 36 tests") |

## 5. Result file format

Every line of a `results/*.jsonl` file is one result. Load them with pandas:

```python
import glob, pandas as pd
d = pd.concat(pd.read_json(f, lines=True) for f in glob.glob("results/grid_w*.jsonl"))
d = d.drop_duplicates(["data", "seed", "noise", "rate", "model", "method"], keep="last")   # a few units were re-run
print(d.groupby(["model", "noise", "rate", "method"]).f1.mean().unstack())
```

| Field | Meaning |
|---|---|
| `data`, `seed` | Dataset name and random seed |
| `noise` | Pattern of missing: `random`, `hard` (borderline positives missed first), `subgroup`, `clean` (no missing), or `real` (NHANES) |
| `rate` | Share of positives recorded as negative (for NHANES the real share, about 0.13) |
| `model` | `tabpfn`, `tabicl` or `lgbm` |
| `method` | `naive` = recorded labels; `threshold` = rescaled cut-off; `confident_learning` = removal of suspect rows; `repair` = relabel suspected positives; `repair_ens`, `repair_strict` = two variants (main grid only); `oracle` = clean labels (NHANES) |
| `f1`, `ap`, `auc`, `bacc`, `rec`, `brier` | Test metrics, scored against the true labels. `f1`, `bacc` and `rec` use the method's own decision rule; `ap`, `auc` and `brier` use the probabilities. |
| `prec`, `found`, `nflip` | Repair only: share of relabelled rows that were truly missed, share of hidden positives found, number of rows relabelled (scored with the true labels) |

| File | Rows | Content |
|---|---|---|
| `results/grid_w0.jsonl`, `grid_w1.jsonl` | 8,468 + 8,325 | TabPFN v2 and LightGBM on the main grid (16,790 unique rows) |
| `results/tabicl_w0.jsonl`, `tabicl_w1.jsonl` | 1,450 + 1,425 | TabICLv2 grid |
| `results/unsw_w0.jsonl` | 255 | CIC-UNSW-NB15, 3 models, 5 seeds |
| `results/nhanes.jsonl` | 300 | NHANES, 3 models, 20 seeds |
| `results_pilot.jsonl` | 684 | Original pilot, unchanged |

## 6. Notes on how the results were produced

- **Run history.** One worker crashed once, on titanic seed 2: the repair step flipped every negative, the model then saw a single class and returned one probability column. `src/run.py` now handles this (`_safe`). The unit was re-run, which is why the grid files hold 16,793 rows for 16,790 unique rows; the analysis keeps the last copy. The default-mode grid was run before the `TABICL=1` and `UNSW=1` options, chunked prediction and that guard were added. They do not change the default-mode computation.
- **Estimator budgets.** TabPFN v2: 4 estimators for final fits, 1 for out-of-fold fits. TabICLv2: 4 and 2. Do not rank the two models against each other.
- **Held-out units.** pima, phoneme, german, yeast1 and page-blocks0 are excluded from every reported number and nothing was tuned on them. vehicle0 to vehicle3 count as one unit. That leaves 15 independent units.
- **Tests.** The 12 headline comparisons were chosen after seeing the results. The alternative family of 36 tests is printed by `src/stats.py`.
- **Determinism.** Seeds are fixed (0 to 4, and 0 to 19 for NHANES), but GPU kernels are not bit-identical across machines, so a re-run can differ in the last digits. The included result files are the reference.
- **UNSW.** A 1,500-row context and a 3,000-row test set were used because a larger context did not fit 6 GB of GPU memory. After removing exact duplicates, 26.4% of flows are attacks.
- **NHANES.** The 20 seeds redraw samples from one group of 7,997 people, so they are not independent evidence. Reference labels (HbA1c of 6.5% or more, or a doctor's diagnosis) are used only for scoring and for the clean-label rows.

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `CUDA out of memory` in TabPFN | Lower the prediction chunk size `CH` in `src/run.py` (default 2000 for the benchmark, 250 for UNSW), or use one worker instead of two. |
| `ModuleNotFoundError: keel_ds` | `pip install --no-deps keel-ds==0.2.5` (the `--no-deps` is required). |
| TabPFN weights fail to download | Download `tabpfn-v2-classifier.ckpt` from the URL in `pilot.py` and place it in this folder. |
| A run stops halfway | Start the same command again. Finished units are skipped. |
| Runs finish instantly and write nothing new | The existing `results/` files already contain the finished units. Move `results/` aside (section 3). |
| Out of RAM | Use one worker. The original runs used two workers on a 16 GB machine. |
| `FileNotFoundError: dataset/Data.csv` | Download the UNSW files into `dataset/` (see `DATA.md`). |

## What was checked for this package

From this folder, `src/make_tables_figures.py` regenerated all eight table fragments and the CSV byte-for-byte, and both figures pixel-for-pixel. `src/stats.py` reproduced the 36-test p-values, `src/nhanes.py 0` the NHANES counts, `src/unsw_summary.py` the UNSW counts and `analyse.py` the pilot table. The long experiments (steps 1 to 4) were not re-run for this package.

## Licence and citation

Fill in the citation and the licence for the code before release. NHANES is US CDC public data. Check the TabPFN and TabICLv2 weight licences and the CIC-UNSW-NB15 terms before redistributing anything derived from them.
