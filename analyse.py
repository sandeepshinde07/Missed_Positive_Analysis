import pandas as pd,sys
from scipy.stats import wilcoxon
d=pd.read_json(sys.argv[1] if len(sys.argv)>1 else "results_pilot.jsonl",lines=True)
# keep only complete runs (2 clean rows + 16 noisy rows)
n=d.groupby(["data","seed"]).model.transform("size");print("dropped partial rows",(n<18).sum());d=d[n==18]
print("datasets",d.data.nunique(),"runs",len(d)//18)
m=d.groupby(["data","noise","model","method"])[["auc","f1","bacc","rec","prec","found"]].mean().reset_index()
print(m.groupby(["noise","model","method"])[["auc","f1","bacc","rec","prec","found"]].mean().round(3).to_string())
for nz in("random","hard"):
  q=m[(m.noise==nz)]
  for me in("auc","f1","bacc"):
    p=q.pivot(index="data",columns=["model","method"],values=me);r=p[("tabpfn","repair")]
    for c in p.columns:
      if c!=("tabpfn","repair"):
        x=r-p[c];print(nz,me,"tabpfn repair vs",c,"mean",round(x.mean(),3),"wins",(x>0).sum(),"losses",(x<0).sum(),"p=%.2g"%wilcoxon(x).pvalue)
