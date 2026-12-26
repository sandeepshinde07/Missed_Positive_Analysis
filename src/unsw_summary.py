"""Prints the CIC-UNSW-NB15 cleaning numbers reported with the results (needs dataset/Data.csv and dataset/Label.csv)."""
import pandas as pd
X=pd.read_csv("dataset/Data.csv");y=(pd.read_csv("dataset/Label.csv").Label>0).astype(int)
print("raw flows",len(y),"| raw features",X.shape[1],"| raw attack share %.1f%%"%(100*y.mean()))
X=X.loc[:,X.nunique()>1];k=~pd.concat([X,y],axis=1).duplicated()
print("constant columns dropped",76-X.shape[1],"| features kept",X.shape[1],"| flows after dropping exact duplicates",int(k.sum()),"| attack share %.1f%%"%(100*y[k].mean()))
