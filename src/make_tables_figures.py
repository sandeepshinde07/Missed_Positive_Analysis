"""Builds outputs/{tables/*.tex,figs/*.pdf}, the tables and figures of the results, from results/*.jsonl only. usage: python src/make_tables_figures.py"""
import glob,os,sys,numpy as np,pandas as pd
sys.path.insert(0,".")
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
os.makedirs("outputs/tables",exist_ok=True);os.makedirs("outputs/figs",exist_ok=True)
rd=lambda g:pd.concat(pd.read_json(f,lines=True) for f in glob.glob(g))
K=["data","seed","noise","rate","model","method"]
d=pd.concat([rd("results/grid_w*.jsonl").drop_duplicates(K),rd("results/tabicl_w*.jsonl").drop_duplicates(K)]);d["rate"]=d.rate.round(2)
d["data"]=d.data.str.split("/").str[-1].str.replace(r"^vehicle\d$","vehicle",regex=True)
DEV={"pima","phoneme","german","yeast1","page-blocks0"}
A=d.groupby(["data","noise","rate","model","method"],as_index=False)[["f1","ap","prec","found"]].mean();H=A[~A.data.isin(DEV)]
M={"tabpfn":"TabPFN v2","tabicl":"TabICLv2","lgbm":"LightGBM"};NZ={"hard":"Borderline-first","random":"Random"}
def tab(df,fmt,path,spec=None):
    cols=list(df.columns);spec=spec or "l"*2+"r"*(len(cols)-2)
    L=[r"\begin{tabular}{%s}"%spec,r"\toprule"," & ".join(cols)+r" \\",r"\midrule"]
    for _,r in df.iterrows(): L.append(" & ".join(str(x) for x in r)+r" \\")
    L+=[r"\bottomrule",r"\end{tabular}"];open(path,"w").write("\n".join(L)+"\n")
def clean(m,met): return H[(H.model==m)&(H.noise=="clean")][met].mean()
def naive(m,nz,r,met):
    q=H[(H.model==m)&(H.noise==nz)&(H.rate==r)&(H.method=="naive")];return q[met].mean() if len(q) else np.nan
# ---- Fig 1: harm curves, F1 (top) and AP (bottom)
col={"tabpfn":"#1b6ca8","tabicl":"#c0392b","lgbm":"#2e8b57"}
fig,ax=plt.subplots(2,2,figsize=(7.16,4.6),sharex=True)
for i,met in enumerate(("f1","ap")):
    for j,nz in enumerate(("hard","random")):
        for m in M:
            xs=[0]+[r for r in(.1,.2,.4,.6) if not np.isnan(naive(m,nz,r,met))];ys=[clean(m,met)]+[naive(m,nz,r,met) for r in xs[1:]]
            ax[i,j].plot([x*100 for x in xs],ys,"o-",color=col[m],label=M[m],ms=4,lw=1.5)
        ax[i,j].set_title(f"{NZ[nz]} pattern",fontsize=9);ax[i,j].grid(alpha=.3)
        ax[i,j].set_ylabel("F1 at fixed 0.5 cut-off" if met=="f1" else "Average precision",fontsize=8)
for a in ax[1]: a.set_xlabel("Share of positives recorded as negative (%)",fontsize=8)
ax[0,0].legend(fontsize=7,loc="lower left");ax[1,0].set_ylim(.8,.95);ax[1,1].set_ylim(.8,.95)
for a in ax.flat: a.tick_params(labelsize=7)
fig.tight_layout();fig.savefig("outputs/figs/harm.pdf");plt.close(fig)
# ---- Table I: harm = clean - naive, F1 and AP
rows=[]
for m in M:
    for nz in("hard","random"):
        row=[M[m],NZ[nz]]
        for met in("f1","ap"):
            for r in(.1,.2,.4,.6):
                v=naive(m,nz,r,met);row.append("--" if np.isnan(v) else f"{clean(m,met)-v:.3f}")
        rows.append(row)
cols=["Model","Pattern"]+[f"F1 {int(r*100)}\\%" for r in(.1,.2,.4,.6)]+[f"AP {int(r*100)}\\%" for r in(.1,.2,.4,.6)]
tab(pd.DataFrame(rows,columns=cols),None,"outputs/tables/harm.tex","ll"+"r"*8)
cl=pd.DataFrame([[M[m],f"{clean(m,'f1'):.3f}",f"{clean(m,'ap'):.3f}"] for m in M],columns=["Model","F1","AP"]);tab(cl,None,"outputs/tables/clean.tex","lrr")
# ---- Table II: what recovers the loss, 40% and 60%
rows=[]
for m in M:
    for nz in("hard","random"):
        for r in(.4,.6):
            q=H[(H.model==m)&(H.noise==nz)&(H.rate==r)].pivot(index="data",columns="method",values="f1")
            rows.append([M[m],NZ[nz],f"{int(r*100)}\\%"]+[f"{q[c].mean():.3f}" for c in("naive","confident_learning","threshold","repair")]+[f"{clean(m,'f1'):.3f}"])
tab(pd.DataFrame(rows,columns=["Model","Pattern","Missed","Recorded","Removal","Cut-off","Repair","Clean"]),None,"outputs/tables/recover.tex","lllrrrrr")
# ---- Table III: repair minus cut-off with tests (headline family of 12)
def holm(p):
    p=np.asarray(p);o=p.argsort();m=len(p);a=np.empty(m);r=0
    for k,i in enumerate(o): r=max(r,(m-k)*p[i]);a[i]=min(r,1)
    return a
rows=[]
for m in M:
    for nz in("hard","random"):
        for r in(.4,.6):
            q=H[(H.model==m)&(H.noise==nz)&(H.rate==r)].pivot(index="data",columns="method",values="f1");x=q.repair-q.threshold
            rows.append([M[m],NZ[nz],f"{int(r*100)}\\%",x.mean(),int((x>0).sum()),int((x<0).sum()),wilcoxon(x).pvalue])
T=pd.DataFrame(rows,columns=["Model","Pattern","Missed","diff","W","L","p"]);T["ph"]=holm(T.p)
T3=T.copy();T3["diff"]=T3["diff"].map("{:+.3f}".format);T3["W / L"]=T3.W.astype(str)+" / "+T3.L.astype(str);T3["p"]=T3.p.map("{:.4f}".format);T3["ph"]=T3.ph.map("{:.4f}".format)
tab(T3[["Model","Pattern","Missed","diff","W / L","p","ph"]].rename(columns={"diff":"Repair $-$ cut-off","ph":"$p_{\\mathrm{Holm}}$"}),None,"outputs/tables/repair_vs_cutoff.tex","lllrrrr")
T.to_csv("outputs/tables/repair_vs_cutoff.csv",index=False)
# ---- Table IV: full grid repair - cut-off (tabpfn, lgbm)
rows=[]
for m in("tabpfn","lgbm"):
    for nz in("hard","random","subgroup"):
        row=[M[m],{"subgroup":"Subgroup"}.get(nz,NZ.get(nz))]
        for r in(.1,.2,.4,.6):
            q=H[(H.model==m)&(H.noise==nz)&(H.rate==r)].pivot(index="data",columns="method",values="f1");row.append(f"{(q.repair-q.threshold).mean():+.3f}")
        rows.append(row)
tab(pd.DataFrame(rows,columns=["Model","Pattern","10\\%","20\\%","40\\%","60\\%"]),None,"outputs/tables/fullgrid.tex","llrrrr")
# ---- Fig 2: F1 by strategy at 40% and 60%
fig,ax=plt.subplots(1,2,figsize=(7.16,2.7),sharey=True);meths=[("naive","Recorded"),("threshold","Cut-off"),("repair","Repair")];w=.24
for j,nz in enumerate(("hard","random")):
    k=0;xt=[];xl=[]
    for m in M:
        for r in(.4,.6):
            q=H[(H.model==m)&(H.noise==nz)&(H.rate==r)].pivot(index="data",columns="method",values="f1")
            for t,(c,lab) in enumerate(meths): ax[j].bar(k+t*w,q[c].mean(),w,color=["#999","#1b6ca8","#c0392b"][t],label=lab if k==0 else None)
            ax[j].hlines(clean(m,"f1"),k-.05,k+3*w,color="k",ls=":",lw=1);xt.append(k+w);xl.append(f"{M[m].replace(' v2','')}\n{int(r*100)}%");k+=1
    ax[j].set_xticks(xt);ax[j].set_xticklabels(xl,fontsize=6);ax[j].set_title(f"{NZ[nz]} pattern",fontsize=9);ax[j].grid(axis="y",alpha=.3);ax[j].tick_params(labelsize=7)
ax[0].set_ylabel("F1 (dotted line: clean labels)",fontsize=8);ax[0].set_ylim(0,1.15);ax[0].legend(fontsize=7,loc="upper center",ncol=3,frameon=False)
fig.tight_layout();fig.savefig("outputs/figs/recover.pdf");plt.close(fig)
# ---- NHANES
n=pd.read_json("results/nhanes.jsonl",lines=True).drop_duplicates(["seed","model","method"])
rows=[]
for m in M:
    q=n[n.model==m].pivot(index="seed",columns="method",values="f1");a=n[n.model==m].pivot(index="seed",columns="method",values="ap");x=q.repair-q.threshold
    rows.append([M[m]]+[f"{q[c].mean():.3f}" for c in("naive","oracle","confident_learning","threshold","repair")]+[f"{a.naive.mean():.3f}",f"{a.oracle.mean():.3f}",f"{a.repair.mean():.3f}",f"{x.mean():+.4f}",f"{int((x>0).sum())} / {int((x<0).sum())}"])
tab(pd.DataFrame(rows,columns=["Model","Recorded","Clean","Removal","Cut-off","Repair","AP rec.","AP clean","AP rep.","Rep.$-$cut","W / L"]),None,"outputs/tables/nhanes.tex","l"+"r"*10)
q=n[n.method=="repair"].groupby("model")[["nflip","prec","found"]].mean().round(3);print("NHANES repair quality\n",q)
# ---- UNSW
u=pd.read_json("results/unsw_w0.jsonl",lines=True).assign(rate=lambda x:x.rate.round(2)).drop_duplicates(["seed","noise","rate","model","method"]);rows=[]
for m in M:
    c=u[(u.model==m)&(u.noise=="clean")].f1.mean()
    for nz in("hard","random"):
        for r in(.4,.6):
            q=u[(u.model==m)&(u.noise==nz)&(u.rate==r)].pivot(index="seed",columns="method",values="f1");x=q.repair-q.threshold
            rows.append([M[m],NZ[nz],f"{int(r*100)}\\%",f"{c:.3f}"]+[f"{q[k].mean():.3f}" for k in("naive","threshold","repair")]+[f"{x.mean():+.3f}",f"{int((x>0).sum())} / {int((x<0).sum())}"])
tab(pd.DataFrame(rows,columns=["Model","Pattern","Missed","Clean","Recorded","Cut-off","Repair","Rep.$-$cut","W / L"]),None,"outputs/tables/unsw.tex","lllrrrrrr")
# ---- dataset table (23)
import pilot as P
rows=[]
for f in open("datasets.txt").read().split():
    X,y=P.load(f);rows.append([f.split("/")[-1][:-4].replace("_","\\_"),len(y),X.shape[1],f"{100*y.mean():.1f}","dev" if f.split("/")[-1][:-4] in DEV else "test"])
D=pd.DataFrame(rows,columns=["Dataset","Rows","Features","Pos. \\%","Role"]).astype(str);h=(len(D)+1)//2
T2=pd.concat([D.iloc[:h].reset_index(drop=True),D.iloc[h:].reset_index(drop=True).reindex(range(h)).fillna("")],axis=1)
tab(T2,None,"outputs/tables/datasets.tex","lrrrl"+"lrrrl")
print("ok")
