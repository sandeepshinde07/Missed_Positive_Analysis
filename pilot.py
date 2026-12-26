import os,sys,time,json,warnings,urllib.request,importlib.util,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedKFold,train_test_split,cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OrdinalEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score,f1_score,balanced_accuracy_score
from lightgbm import LGBMClassifier
from tabpfn import TabPFNClassifier
import torch
P=importlib.util.find_spec("keel_ds").submodule_search_locations[0]+"/data/"
W="tabpfn-v2-classifier.ckpt"   # official TabPFN v2 weights, about 29 MB, downloaded once
if not os.path.exists(W): urllib.request.urlretrieve("https://storage.googleapis.com/tabpfn-v2-model-files/05152025/"+W,W)
DEV="cuda" if torch.cuda.is_available() else "cpu"
def tab(n): return TabPFNClassifier(model_path=W,n_estimators=n,device=DEV,ignore_pretraining_limits=True,random_state=0)
def lgb(n): return LGBMClassifier(n_estimators=150,learning_rate=.05,num_leaves=15,min_child_samples=10,verbose=-1,n_jobs=1,random_state=0)
def load(f):
    d=pd.read_csv(P+f,header=None,skipinitialspace=True,na_values=["?","<null>"]).dropna()
    y=d.iloc[:,-1].astype(str).str.strip();X=d.iloc[:,:-1].copy()
    for c in X:
        if not pd.api.types.is_numeric_dtype(X[c]): X[c]=OrdinalEncoder().fit_transform(X[[c]].astype(str))
    return X.to_numpy(float),(y==y.value_counts().idxmin()).to_numpy(int)
def corrupt(X,y,kind,rate,rng):
    s=y.copy();pos=np.where(y==1)[0];k=int(rate*len(pos))
    if kind=="random": w=np.ones(len(pos))
    else:
        p=cross_val_predict(make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)),X,y,cv=5,method="predict_proba")[pos,1]
        w=np.exp(-3*p.argsort().argsort()/len(pos))   # borderline positives are missed more often
    s[rng.choice(pos,k,replace=False,p=w/w.sum())]=0
    return s
def fitp(mk,X,s,Xt,n): return mk(n).fit(X,s).predict_proba(Xt)[:,1]
def oof(mk,X,s):
    o=np.zeros(len(s))
    for a,b in StratifiedKFold(5,shuffle=True,random_state=0).split(X,s): o[b]=fitp(mk,X[a],s[a],X[b],1)
    return o
def score(y,p,t=.5): h=(p>=t).astype(int);return dict(auc=roc_auc_score(y,p),f1=f1_score(y,h),bacc=balanced_accuracy_score(y,h),rec=h[y==1].mean())
def run(f,seed,out):
    X,y=load(f);rng=np.random.default_rng(seed)
    n=min(len(y),1200);i,_=train_test_split(np.arange(len(y)),train_size=n,stratify=y,random_state=seed) if n<len(y) else (np.arange(n),0)
    a,b=train_test_split(i,train_size=n//2,stratify=y[i],random_state=seed)
    X0,y0,Xt,yt=X[a],y[a],X[b],y[b];name=f.split("/")[-1][:-4]
    def rec(kind,rate,m,meth,sc,**k): out.write(json.dumps(dict(data=name,seed=seed,noise=kind,rate=rate,model=m,method=meth,**sc,**k))+"\n");out.flush()
    for m,mk in(("tabpfn",tab),("lgbm",lgb)):
        rec("clean",0,m,"naive",score(yt,fitp(mk,X0,y0,Xt,4)))
    for kind in("random","hard"):
        s=corrupt(X0,y0,kind,.4,np.random.default_rng(seed))
        for m,mk in(("tabpfn",tab),("lgbm",lgb)):
            p=fitp(mk,X0,s,Xt,4);rec(kind,.4,m,"naive",score(yt,p))
            o=oof(mk,X0,s);c=o[s==1].mean();cn=(1-o)[s==0].mean()
            rec(kind,.4,m,"threshold",score(yt,p,.5*c))
            bad=((s==0)&(o>=c))|((s==1)&(1-o>=cn))
            rec(kind,.4,m,"confident_learning",score(yt,fitp(mk,X0[~bad],s[~bad],Xt,4)))
            r=s.copy();fl=(s==0)&(o>=.5*c);r[fl]=1
            rec(kind,.4,m,"repair",score(yt,fitp(mk,X0,r,Xt,4)),prec=float(y0[fl].mean()) if fl.any() else None,found=float(fl[(y0==1)&(s==0)].mean()))
if __name__=="__main__":
    # usage: python pilot.py [number of seeds] [optional: only the first N datasets]
    seeds=int(sys.argv[1]) if len(sys.argv)>1 else 1
    sets=open("datasets.txt").read().split()[:int(sys.argv[2]) if len(sys.argv)>2 else None]
    with open("results_new.jsonl","w") as out:
        for s in range(seeds):
            for f in sets:
                t=time.time();run(f,s,out);print(f,s,round(time.time()-t,1),"s",flush=True)
