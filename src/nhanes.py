"""NHANES 2017-Mar 2020, real missed positives = undiagnosed diabetes. usage: python src/nhanes.py SEEDS
s (recorded) = told by a doctor; y (reference, scoring/oracle only) = s or HbA1c >= 6.5. Repair sees s only."""
import sys,os,json,time,numpy as np,pandas as pd,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."));sys.path.insert(0,os.path.dirname(__file__))
D=os.path.join(os.path.dirname(__file__),"..","nhanes")
FEAT={"P_DEMO":["RIAGENDR","RIDAGEYR","RIDRETH3","DMDEDUC2","DMDMARTZ","DMDBORN4","INDFMPIR"],"P_BMX":["BMXWT","BMXHT","BMXBMI","BMXWAIST"],
 "P_BPXO":["BPXOSY1","BPXOSY2","BPXOSY3","BPXODI1","BPXODI2","BPXODI3"],"P_SMQ":["SMQ020"],"P_ALQ":["ALQ111","ALQ121"],
 "P_PAQ":["PAQ605","PAQ620","PAQ635","PAQ650","PAQ665","PAD680"],"P_BPQ":["BPQ020","BPQ080"],"P_MCQ":["MCQ300C"]}
BANNED=("LBX","LBD","DIQ","DID","RXD","RXQ")  # labs (HbA1c, glucose, insulin), diabetes questions, medicines
def load():
    r=lambda f:pd.read_sas(f"{D}/{f}.xpt",format="xport",encoding="latin-1")
    d=r("P_DEMO").merge(r("P_DIQ")[["SEQN","DIQ010"]],on="SEQN").merge(r("P_GHB"),on="SEQN",how="left")
    d=d[(d.RIDAGEYR>=20)&d.DIQ010.isin([1,2])]          # adults; borderline/refused/don't-know dropped (decided before any model run)
    d=d[d.LBXGH.notna()|(d.DIQ010==1)]                  # a non-diagnosed person needs an HbA1c result to be labelled
    s=(d.DIQ010==1).astype(int).to_numpy();y=((d.DIQ010==1)|(d.LBXGH>=6.5)).astype(int).to_numpy()
    cols=[]
    for f,c in FEAT.items():
        if f=="P_DEMO": continue
        d=d.merge(r(f)[["SEQN"]+c],on="SEQN",how="left")
    cols=[c for f in FEAT.values() for c in f]
    assert not [c for c in cols if c.startswith(BANNED)],"banned feature"
    X=d[cols].apply(pd.to_numeric,errors="coerce")
    for c in X:  # refused / don't-know codes -> missing (codes per codebook; continuous columns have none)
        codes=[7777,9999] if c=="PAD680" else [77,99] if c in("DMDMARTZ","DMDBORN4","ALQ121") else [7,9] if c in("DMDEDUC2","SMQ020","ALQ111","BPQ020","BPQ080","MCQ300C") or c.startswith("PAQ") else []
        X[c]=X[c].mask(X[c].isin(codes))
    X=X.fillna(X.median());assert len(X)==len(s)
    assert (y[s==1]==1).all(),"recorded positive must be reference positive"
    return X.to_numpy(float),s,y,cols
if __name__=="__main__":
    import run as R,pilot as P
    from sklearn.model_selection import train_test_split
    from tabicl import TabICLClassifier
    R.CH=250;seeds=int(sys.argv[1]);X,s,y,cols=load()
    print("n",len(y),"features",len(cols),"recorded pos",s.sum(),"ref pos",y.sum(),"hidden",int(((s==0)&(y==1)).sum()),flush=True)
    M=(("tabpfn",P.tab),("tabicl",lambda n:TabICLClassifier(device=P.DEV,n_estimators=max(n,2),random_state=0)),("lgbm",P.lgb))
    fn="results/nhanes.jsonl";done=set()
    if os.path.exists(fn): done={(j["seed"],j["model"],j["method"]) for j in map(json.loads,open(fn))}
    with open(fn,"a") as out:
        for seed in range(seeds):
            t=time.time();a,b=train_test_split(np.arange(len(y)),train_size=1500,test_size=2500,stratify=y,random_state=seed)
            X0,s0,y0,Xt,yt=X[a],s[a],y[a],X[b],y[b]   # context carries recorded labels s0; test is scored against y (reference)
            for m,mk in M:
                def rec(meth,p,t_=.5,**k):
                    if (seed,m,meth) not in done: out.write(json.dumps(dict(data="nhanes",seed=seed,noise="real",rate=float(((s0==0)&(y0==1)).sum()/y0.sum()),model=m,method=meth,**R.sc(yt,p,t_),**k))+"\n");out.flush()
                rec("oracle",P.fitp(mk,X0,y0,Xt,4))
                p=P.fitp(mk,X0,s0,Xt,4);rec("naive",p)
                o=R.oof(mk,X0,s0,0);c=o[s0==1].mean();cn=(1-o)[s0==0].mean()
                rec("threshold",p,.5*c)
                bad=((s0==0)&(o>=c))|((s0==1)&(1-o>=cn));rec("confident_learning",P.fitp(mk,X0[~bad],s0[~bad],Xt,4))
                fl=(s0==0)&(o>=.5*c);r=s0.copy();r[fl]=1   # repair sees recorded labels only
                rec("repair",P.fitp(mk,X0,r,Xt,4),nflip=int(fl.sum()),prec=float(y0[fl].mean()) if fl.any() else None,found=float(fl[(y0==1)&(s0==0)].mean()))
            print("seed",seed,round(time.time()-t),"s",flush=True)
