"""Descriptive recording-level replay on a previously used cohort (not an independent test)."""
import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

p=argparse.ArgumentParser()
for arg in ("project","data_root","output"): p.add_argument(arg,type=Path)
a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=True)
os.environ["MEP_OUTPUT_DIR"]=str(a.output)
sys.path.insert(0,str(a.project.resolve()/"05_Research_Code/MEP_Revision"))
import mep_revision as m
from pmtools.schema import Signal
from pmtools.signals import base_features,UnavailableSignal
original=m.SOURCE/"04_Results/P9_full_20261011_v1/af_afl_classical_full"
pars=json.loads((original/"policy.json").read_text())
b={ast.literal_eval(k):v for k,v in pars["bins"].items()}
g=pars["global_gain"]; ratio=pars["latency_ratio"]
pq=pars["quality_threshold_primary"]; sq=pars["quality_threshold_secondary"]
models=[m.load_parameter_model(original/"models"/k) for k in ("primary","secondary")]
data=pd.read_csv(m.FROZEN_CACHE)
pol=data[data.role=="policy"]; cal=data[data.role=="conformal"]
benefit=lambda x:m.benefit_calls(x,b,g,ratio)
target=float(m.equal_person_weights(pol)@benefit(pol))
_,boundary=m.select_rule(pol,"uncertainty",target)
rules={"PPG":lambda x:np.zeros(len(x),bool),"uncertainty":lambda x:m.select_rule(x,"uncertainty",target,boundary=boundary)[0],
       "benefit":benefit}
cuts={k:m.quantile(m.execute(cal,f(cal),1,pq,sq)["final"],cal.label.to_numpy())[0] for k,f in rules.items()}
def features(arr,mod):
    try: x=base_features(Signal(arr,125.,'source units'),mod)
    except UnavailableSignal: return None
    st=np.clip(1-x[11]/.5,0,1) if x[9]*10>=2 else 0
    return x,float(np.clip((.30*x[7]+.20*(1-x[8])+.25*st+.15*x[13])/.9,0,1))
outputs=[]; seen=set()
for label,group in [(0,"non_af"),(1,"af")]:
    files=sorted((a.data_root/("mimic_perform_"+group+"_csv")).rglob("*_data.csv"))
    assert len(files)==(19 if label else 16)
    for f in files:
        code=f.name.removesuffix("_data.csv")
        meta=f.with_name(code+"_fix.txt").read_text()
        ident=re.search(r"Original Subject ID:\s*(\w+)",meta).group(1)
        assert ident not in seen and "Sampling frequency: 125 Hz" in meta
        seen.add(ident)
        raw=pd.read_csv(f)
        times=raw.Time.to_numpy()
        assert np.allclose(np.diff(times),.008,atol=1e-6)
        windows=len(raw)//1250
        rows=[]; pri=[]; sec=[]
        for i in range(windows):
            block=raw.iloc[i*1250:(i+1)*1250]
            left=features(block.PPG.to_numpy(),'BVP');right=features(block.ECG.to_numpy(),'ECG')
            if left is None or right is None: continue
            pri.append(left[0]);sec.append(right[0])
            rows.append(dict(subject=code,label=label,window_key=f"{code}|{i*10}",primary_quality=left[1],secondary_quality=right[1]))
        frame=pd.DataFrame(rows)
        if rows:
            frame["primary_probability"]=models[0].predict(pri)
            frame["secondary_probability"]=models[1].predict(sec)
        for name,rule in rules.items():
            nr=nc=pos=0
            if rows:
                r=m.execute(frame,rule(frame),cuts[name],pq,sq)
                nr=int(r["report"].sum());nc=int(r["calls"].sum());pos=int((r["report"] & (r["sets"]==2)).sum())
            vote="withheld" if 2*pos==nr else str(int(2*pos>nr))
            outputs.append(dict(record=code,group=group,rule=name,total_blocks=windows,eligible=len(rows),reported=nr,called=nc,positive_reports=pos,
                                record_decision=vote,disposition="withheld" if vote=="withheld" else ("correct" if int(vote)==label else "wrong"),
                                report_fraction=nr/len(rows) if rows else np.nan,call_fraction=nc/len(rows) if rows else np.nan))
        print(code,len(rows),flush=True)
res=pd.DataFrame(outputs)
res.to_csv(a.output/"mimic_records.csv",index=False)
summary=res.groupby(["rule","group"]).agg(records=("record","size"),blocks=("total_blocks","sum"),eligible=("eligible","sum"),call=("call_fraction","mean"),
    report=("report_fraction","mean"),correct=("disposition",lambda x:(x=="correct").sum()),wrong=("disposition",lambda x:(x=="wrong").sum()),withheld=("disposition",lambda x:(x=="withheld").sum())).reset_index()
summary.to_csv(a.output/"mimic_summary.csv",index=False)
print(summary.to_string(index=False))
