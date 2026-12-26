"""Tables + tests on results/grid_w*.jsonl. usage: python src/stats.py [model] [metric]
Dev datasets are excluded from tests (settings chosen there only). vehicle0-3 averaged into one unit. Holm over all comparisons shown."""
import sys,glob,pandas as pd,numpy as np
from scipy.stats import wilcoxon
model=sys.argv[1] if len(sys.argv)>1 else "tabpfn";met=sys.argv[2] if len(sys.argv)>2 else "f1"
d=pd.concat(pd.read_json(f,lines=True) for f in glob.glob("results/grid_w*.jsonl")+glob.glob("results/tabicl_w*.jsonl"))
d=d.drop_duplicates(["data","seed","noise","rate","model","method"],keep="last")
d["data"]=d.data.str.split("/").str[-1].str.replace(r"^vehicle\d$","vehicle",regex=True)
DEV={"pima","phoneme","german","yeast1","page-blocks0"}
d=d.groupby(["data","noise","rate","model","method"],as_index=False)[["auc","f1","bacc","rec","ap","brier","prec","found","nflip"]].mean()
cl=d[(d.noise=="clean")&(d.model==model)].set_index("data")[met]
t=d[(d.model==model)&(d.noise!="clean")]
print(f"{model} {met}: mean over datasets (clean oracle = {cl.mean():.3f}); DEV excluded\n")
tt=t[~t.data.isin(DEV)]
print(tt.pivot_table(index=["noise","rate"],columns="method",values=met).round(3).to_string())
rows=[]
for (nz,r),g in tt.groupby(["noise","rate"]):
    p=g.pivot(index="data",columns="method",values=met)
    for a in ("repair","repair_ens","repair_strict"):
        x=(p[a]-p["threshold"]).dropna()
        if len(x)>5 and (x!=0).any(): rows.append((nz,r,a,x.mean(),(x>0).sum(),(x<0).sum(),wilcoxon(x).pvalue))
s=pd.DataFrame(rows,columns=["noise","rate","method","diff_vs_threshold","wins","losses","p"])
m=len(s);o=s.p.argsort().values;adj=np.empty(m);run=0
for k,i in enumerate(o): run=max(run,(m-k)*s.p.values[i]);adj[i]=min(run,1)
s["p_holm"]=adj;print("\nvs threshold (Holm over",m,"tests)\n",s.round(4).to_string(index=False))
