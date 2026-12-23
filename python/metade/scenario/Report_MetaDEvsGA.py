import json, sys, os, numpy as np
from scipy.stats import wilcoxon
from metade.scenario import Scenario_GuardVariants as GV, Scenario_GuardHoldout as GH
from metade.functions import build_rate_model as RM
def a12(x,y): return float(((x[:,None]>y[None,:]).sum()+0.5*(x[:,None]==y[None,:]).sum())/(len(x)*len(y)))
def verdict(x,y):
    d=x-y
    if np.all(d==0): return "tie",1.0
    p=float(wilcoxon(x,y).pvalue); return (("win" if np.median(d)>0 or d.sum()>0 else "loss") if p<0.05 else "tie"), p
out={"interference":os.environ.get("METADE_INTERFERENCE","associated"),"fam":{}}
for fam in ("floor45","floor45small","floor45area20"):
    GV.use_family(fam); rows=[]
    for _,M,K in GV.CELLS:
        d=GH.picks(M,K)["d"]; f=d["fresh"]
        r={"M":M,"K":K,"fresh_feas":int((f>0).sum()),"fresh_mean":float(f.mean())}
        for a in ("GA","HGA"):
            g=d["conv_"+a][:,-1]; v,p=verdict(f,g); m=(f>0)&(g>0)
            r[a]={"verdict":v,"p":p,"a12":a12(f,g),"feas":int((g>0).sum()),"mean":float(g.mean()),
                  "gain_both_feas_pct":float(100*(f[m].mean()/g[m].mean()-1)) if m.any() else None,
                  "wins":int((f>g).sum())}
        rows.append(r)
    out["fam"][fam]=rows
json.dump(out,open(sys.argv[1],"w"),indent=1)
