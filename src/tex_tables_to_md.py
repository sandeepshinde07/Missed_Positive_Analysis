"""Result tables (LaTeX fragments in outputs/tables) -> results_tables.md. usage: python src/tex_tables_to_md.py"""
import re
CAPTIONS={'clean': 'Clean-label reference performance (mean over 15 held-out units).', 'harm': 'Harm $\\Delta_m(\\rho)$ of using recorded labels: clean-label metric minus recorded-label metric, for F1 at the 0.5 cut-off and for average precision (AP), by missed share. Larger is worse. TabICLv2 was run at 40\\% and 60\\% only.', 'recover': "F1 of each strategy at 40\\% and 60\\% missed positives (mean over 15 held-out units). ``Recorded'' uses the noisy labels at the default cut-off, ``Removal'' drops suspect rows, ``Cut-off'' uses the rescaled threshold, ``Repair'' relabels suspected missed positives, ``Clean'' is the clean-label reference.", 'repair_vs_cutoff': 'Repair minus cut-off, F1 (mean over 15 units), paired Wilcoxon test over units; W/L are units where repair wins or loses. $p_{\\mathrm{Holm}}$ is Holm-adjusted over these 12 tests.', 'nhanes': "NHANES 2017--2020, real missed positives (undiagnosed diabetes). Mean over 20 seeds of F1 and average precision (AP). ``Clean'' trains on reference labels. Rep.$-$cut is repair minus cut-off in F1; W/L are seeds where repair wins or loses. The seeds resample one population and are not independent.", 'unsw': 'CIC-UNSW-NB15 (simulated missing; 1{,}500-row context, 3{,}000-row test; mean F1 over five seeds). W/L are seeds where repair wins or loses against the cut-off.', 'datasets': "The 23 KEEL benchmark datasets: rows after dropping missing values, features, positive (minority) share, and role. ``dev'' datasets are excluded from all reported numbers.", 'fullgrid': 'Repair minus cut-off in F1 (mean over 15 units) over the full grid, by missed share.'}
ORDER=["clean","harm","recover","repair_vs_cutoff","nhanes","unsw","datasets","fullgrid"]  # numbering I to VIII
ROM=["","I","II","III","IV","V","VI","VII","VIII"]
def plain(s):
    for a,b in [(r"\%","%"),(r"\_","_"),("$-$","−"),(r"$p_{\mathrm{Holm}}$","p_Holm"),(r"$\Delta_m(\rho)$","Δm(ρ)"),("``","“"),("''","”"),("{,}",","),("--","–"),(r"\emph",""),(r"\textbf","")]: s=s.replace(a,b)
    return re.sub(r"[{}]","",s).replace("$","").strip()
out=["# Result tables, as Markdown","","Generated from `outputs/tables/*.tex`, which `src/make_tables_figures.py` writes from `results/*.jsonl`.",""]
for n,fn in enumerate(ORDER,1):
    t=open(f"outputs/tables/{fn}.tex",encoding="utf-8").read();body=re.search(r"\\toprule(.*)\\bottomrule",t,re.S).group(1);head,rows=body.split("\\midrule")
    cells=lambda l:[plain(c) for c in re.sub(r"\\\\\s*$","",l.strip()).split(" & ")]
    H=cells(head.strip());R=[cells(l) for l in rows.strip().splitlines() if l.strip()]
    out+=[f"## Table {ROM[n]}. {plain(CAPTIONS[fn])}","","| "+" | ".join(H)+" |","|"+"|".join("---" for _ in H)+"|"]+["| "+" | ".join(r)+" |" for r in R]+["",f"_source: `outputs/tables/{fn}.tex`_",""]
open("results_tables.md","w",encoding="utf-8").write("\n".join(out));print(n,"tables")
