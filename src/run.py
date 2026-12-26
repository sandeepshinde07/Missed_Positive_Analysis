"""Resumable grid runner. usage: python src/run.py WORKER NWORKERS SEEDS [datasets_limit]
Writes results/grid_w{WORKER}.jsonl, one line per (data,seed,noise,rate,model,method). Reuses pilot.py helpers."""
import sys,os,json,time,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import pilot as P
from sklearn.model_selection import StratifiedKFold,train_test_split
from sklearn.metrics import average_precision_score,brier_score_loss
def _safe(mk,X,s,Xt,n):  # repair can flip every negative (titanic); chunked predict so 20k test rows fit a 6 GB GPU
    if len(set(s))==1: return np.full(len(Xt),float(s[0]))
    m=mk(n).fit(X,s);return np.concatenate([m.predict_proba(Xt[i:i+CH])[:,1] for i in range(0,len(Xt),CH)])
P.fitp=_safe
RATES=(.1,.2,.4,.6);KINDS=("random","hard","subgroup");MODELS=(("tabpfn",P.tab),("lgbm",P.lgb))
TAG="grid"
if os.environ.get("TABICL"):  # targeted second-model run: TabICLv2 only, hard+random, 40/60%
    from tabicl import TabICLClassifier
    MODELS=(("tabicl",lambda n:TabICLClassifier(device=P.DEV,n_estimators=max(n,2),random_state=0)),);RATES=(.4,.6);KINDS=("random","hard");TAG="tabicl"

def corrupt(X,y,kind,rate,seed):
    # same as pilot for random/hard (identical rng use); subgroup = positives below median of one random feature missed 4x more
    if kind!="subgroup": return P.corrupt(X,y,kind,rate,np.random.default_rng(seed))
    rng=np.random.default_rng(seed);s=y.copy();pos=np.where(y==1)[0];f=rng.integers(X.shape[1])
    w=np.where(X[pos,f]<=np.median(X[pos,f]),4.,1.);s[rng.choice(pos,int(rate*len(pos)),replace=False,p=w/w.sum())]=0
    return s
def oof(mk,X,s,fs):
    o=np.zeros(len(s))
    for a,b in StratifiedKFold(5,shuffle=True,random_state=fs).split(X,s): o[b]=P.fitp(mk,X[a],s[a],X[b],1)
    return o
def sc(y,p,t=.5):
    r=P.score(y,p,t);r["ap"]=average_precision_score(y,p);r["brier"]=brier_score_loss(y,np.clip(p,0,1));return r

CTX=TEST=None;LOAD=P.load;FS=(0,1,2);CH=2000
if os.environ.get("UNSW"):  # UNSW-NB15 / CICFlowMeter: any attack = positive, big context, natural-rate test set
    import pandas as pd
    def LOAD(f):
        X=pd.read_csv("dataset/Data.csv");y=(pd.read_csv("dataset/Label.csv").Label>0).astype(int)
        X=X.loc[:,X.nunique()>1];k=~pd.concat([X,y],axis=1).duplicated()  # drop exact duplicates: they would leak between context and test
        return X[k].to_numpy(float),y[k].to_numpy(int)
    from tabicl import TabICLClassifier
    MODELS=(("tabpfn",P.tab),("tabicl",lambda n:TabICLClassifier(device=P.DEV,n_estimators=max(n,2),random_state=0)),("lgbm",P.lgb))
    RATES=(.4,.6);KINDS=("random","hard");FS=(0,);CH=250;CTX=int(os.environ.get("CTX",1500));TEST=int(os.environ.get("TEST",3000));TAG="unsw"
def run(f,seed,out,done):
    X,y=LOAD(f);name=f.split("/")[-1][:-4]
    if CTX: a,b=train_test_split(np.arange(len(y)),train_size=CTX,test_size=TEST,stratify=y,random_state=seed)
    else:
        n=min(len(y),1200);i,_=train_test_split(np.arange(len(y)),train_size=n,stratify=y,random_state=seed) if n<len(y) else (np.arange(n),0)
        a,b=train_test_split(i,train_size=n//2,stratify=y[i],random_state=seed)
    X0,y0,Xt,yt=X[a],y[a],X[b],y[b]
    def rec(kind,rate,m,meth,s,**k):
        out.write(json.dumps(dict(data=name,seed=seed,noise=kind,rate=rate,model=m,method=meth,**s,**k))+"\n");out.flush()
    for m,mk in MODELS:
        if (name,seed,"clean",0,m) not in done: rec("clean",0,m,"naive",sc(yt,P.fitp(mk,X0,y0,Xt,4)))
    for kind in KINDS:
        for rate in RATES:
            s=corrupt(X0,y0,kind,rate,seed)
            for m,mk in MODELS:
                if (name,seed,kind,rate,m) in done: continue
                p=P.fitp(mk,X0,s,Xt,4);rec(kind,rate,m,"naive",sc(yt,p))
                os_=[oof(mk,X0,s,fs) for fs in FS];o=os_[0];c=o[s==1].mean();cn=(1-o)[s==0].mean()
                rec(kind,rate,m,"threshold",sc(yt,p,.5*c))
                bad=((s==0)&(o>=c))|((s==1)&(1-o>=cn))
                rec(kind,rate,m,"confident_learning",sc(yt,P.fitp(mk,X0[~bad],s[~bad],Xt,4)))
                flags={"repair":(s==0)&(o>=.5*c)}   # = pilot method
                if len(FS)==3: flags.update({"repair_ens":np.all([(s==0)&(q>=.5*q[s==1].mean()) for q in os_],0),  # flagged in all 3 fold splits
                       "repair_strict":(s==0)&(o>=.75*c)})
                for meth,fl in flags.items():
                    r=s.copy();r[fl]=1
                    rec(kind,rate,m,meth,sc(yt,P.fitp(mk,X0,r,Xt,4)),nflip=int(fl.sum()),prec=float(y0[fl].mean()) if fl.any() else None,found=float(fl[(y0==1)&(s==0)].mean()))

if __name__=="__main__":
    w,nw,seeds=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
    sets=["unsw.dat"] if os.environ.get("UNSW") else open("datasets.txt").read().split()[:int(sys.argv[4]) if len(sys.argv)>4 else None]
    os.makedirs("results",exist_ok=True);fn=f"results/{TAG}_w{w}.jsonl";done=set()
    if os.path.exists(fn):
        import collections;cnt=collections.Counter()
        for l in open(fn):
            try: d=json.loads(l)
            except: continue
            cnt[(d["data"],d["seed"],d["noise"],d["rate"],d["model"])]+=1
        done={k for k,v in cnt.items() if v==(1 if k[2]=="clean" else (6 if len(FS)==3 else 4))}  # complete units only; partial units are rerun (duplicates dropped in analysis)
    jobs=[(s,f) for s in range(seeds) for f in sets][w::nw]
    with open(fn,"a") as out:
        for s,f in jobs:
            t=time.time();run(f,s,out,done);print(f,s,round(time.time()-t,1),"s",flush=True)
