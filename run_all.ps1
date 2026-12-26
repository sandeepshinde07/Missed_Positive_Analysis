# Windows PowerShell version of run_all.sh. Run from this folder inside the activated virtual environment.
# Steps 1 to 4 re-run the experiments (hours, GPU). Step 5 only regenerates tables and figures from results/ (minutes, no GPU).
$ErrorActionPreference = "Stop"

python pilot.py 1 2                       # quick check, writes results_new.jsonl
python analyse.py                         # pilot table

# 1. Main grid (TabPFN v2 + LightGBM): two workers in parallel
$w = 0,1 | ForEach-Object { Start-Process python -ArgumentList "src/run.py $_ 2 5" -NoNewWindow -PassThru }
$w | Wait-Process

# 2. TabICLv2 grid
$env:TABICL = "1"
$w = 0,1 | ForEach-Object { Start-Process python -ArgumentList "src/run.py $_ 2 5" -NoNewWindow -PassThru }
$w | Wait-Process
Remove-Item Env:TABICL

# 3. CIC-UNSW-NB15 (needs dataset/Data.csv and dataset/Label.csv, see DATA.md)
python src/unsw_summary.py
$env:UNSW = "1"; python src/run.py 0 1 5; Remove-Item Env:UNSW

# 4. NHANES
python src/nhanes.py 20

# 5. Statistics, tables and figures
python src/stats.py tabpfn f1
python src/make_tables_figures.py
python src/tex_tables_to_md.py
