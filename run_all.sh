#!/usr/bin/env bash
# Exact commands behind every result in this package. Run from this folder, inside the Python environment of requirements.txt.
# Observed wall time on one RTX 3050 6 GB laptop GPU: quick check 2 min; main grid about 3.5 h (2 workers); TabICLv2 grid about 1.5 h; UNSW about 80 min; NHANES about 40 min.
# On Windows PowerShell set variables with  $env:TABICL=1; python src/run.py 0 2 5  instead of  TABICL=1 python ...
set -e

# 0. Quick check (2 datasets, 1 seed) and the pilot table
python pilot.py 1 2                      # writes results_new.jsonl (quick-check output only)
python analyse.py                        # prints the pilot table from results_pilot.jsonl

# 1. Main grid: TabPFN v2 + LightGBM, 23 datasets x 5 seeds x 3 patterns x 4 rates -> results/grid_w0.jsonl, grid_w1.jsonl
#    Resumable: re-running skips finished units. Run the two workers in parallel (separate terminals or with &).
python src/run.py 0 2 5 &
python src/run.py 1 2 5 &
wait

# 2. TabICLv2 targeted grid (random + borderline-first, 40% and 60%) -> results/tabicl_w0.jsonl, tabicl_w1.jsonl
TABICL=1 python src/run.py 0 2 5 &
TABICL=1 python src/run.py 1 2 5 &
wait

# 3. CIC-UNSW-NB15 application (needs dataset/Data.csv and dataset/Label.csv, see DATA.md) -> results/unsw_w0.jsonl
python src/unsw_summary.py
UNSW=1 python src/run.py 0 1 5

# 4. NHANES real missed positives (20 seeds) -> results/nhanes.jsonl   (reads nhanes/*.xpt)
python src/nhanes.py 20

# 5. Statistics, tables and figures from the result files (no GPU needed; steps 1-4 can be skipped, the result files are included)
python src/stats.py tabpfn f1            # interim tables + 36-test Holm family (Holm-adjusted p 0.22 and 0.055 for repair at 40% and 60% hard)
python src/make_tables_figures.py                 # outputs/tables/*.tex and outputs/figs/*.pdf (all result tables and figures)
python src/tex_tables_to_md.py           # results_tables.md (the same tables in Markdown)
