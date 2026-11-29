"""Replay and extend the frozen VitalDB analysis. Input: extracted v1.1.0 project."""
import argparse
import ast
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("project", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
os.environ["MEP_OUTPUT_DIR"] = str(out)
sys.path.insert(0, str(args.project.resolve() / "05_Research_Code/MEP_Revision"))
import mep_revision as m

cache = pd.read_csv(m.FROZEN_CACHE, dtype={"record": str})
assert not cache.window_key.duplicated().any()
assert cache.groupby("subject").role.nunique().max() == 1
train, policy, cal, ev = [cache[cache.role.eq(role)].reset_index(drop=True)
                         for role in ("train", "policy", "conformal", "evaluation")]
assert [x.subject.nunique() for x in (train, policy, cal, ev)] == [71, 15, 15, 60]
assert len(ev) == 5813
params = json.loads((m.SOURCE / "04_Results/P9_full_20261011_v1/af_afl_classical_full/policy.json").read_text())
bins = {ast.literal_eval(k): v for k, v in params["bins"].items()}
gain = params["global_gain"]
ratio = params["latency_ratio"]
pq, sq = params["quality_threshold_primary"], params["quality_threshold_secondary"]
benefit = lambda x: m.benefit_calls(x, bins, gain, ratio)
target = float(m.equal_person_weights(policy) @ benefit(policy))
def uncertainty_rule(group, rate):
    _, boundary = m.select_rule(group, "uncertainty", rate)
    return lambda x: m.select_rule(x, "uncertainty", rate, boundary=boundary)[0]

never = lambda x: np.zeros(len(x), bool)
uncertain = uncertainty_rule(policy, target)
def cutoff(calibration, calls, threshold):
    p = m.execute(calibration, calls, 1, threshold, sq)["final"]
    return m.quantile(p, calibration.label.to_numpy())[0]

def persons(frame, result, name, threshold):
    passed = np.where(result["calls"], frame.secondary_quality >= sq, frame.primary_quality >= threshold)
    g = m.person_metrics(frame, result, name).set_index("subject")
    extra = pd.DataFrame({"subject": frame.subject, "gate_pass": passed, "primary_pass":frame.primary_quality >= threshold,
                          "correct":result["report"] & ~result["wrong"], "withheld":~result["report"]})
    return g.join(extra.groupby("subject").mean()).reset_index()

ref = cutoff(cal, never(cal), pq)
tables, detail, individuals = [], [], []
rng = np.random.default_rng(m.SEED)
ids = sorted(ev.subject.unique())
y = ev.drop_duplicates("subject").set_index("subject").loc[ids, "label"].to_numpy()
draws = np.column_stack([rng.choice(np.flatnonzero(y == k), (10000, 30)) for k in (0, 1)])
def difference(x, z):
    d = x.set_index("subject").loc[ids,"loss"].to_numpy() - z.set_index("subject").loc[ids,"loss"].to_numpy()
    return [d.mean(), *np.quantile(d[draws].mean(axis=1), [.025, .975])]
metrics = ["loss","call","report","wrong","risk","coverage","correct","withheld","gate_pass","primary_pass","cost"]
def save(group, name, frame, calls, c, threshold):
    result = m.execute(frame, calls, c, threshold, sq)
    g = persons(frame,result,name,threshold)
    individuals.append(g.assign(analysis=group))
    tables.append(dict(analysis=group, rule=name, cutoff=c, **g[metrics].mean().to_dict()))
    for label, h in g.groupby("label"):
        detail.append(dict(analysis=group,rule=name,label=int(label),people=len(h), **h[metrics].mean().to_dict()))
    return g, result

contrasts = []
for kind in ("common","own"):
    groups = {}
    for name, rule in (("PPG",never),("uncertainty",uncertain),("benefit",benefit)):
        c = ref if kind == "common" else cutoff(cal,rule(cal),pq)
        groups[name], res = save(kind,name,ev,rule(ev),c,pq)
    for right in ("PPG","uncertainty"):
        d,lo,hi = difference(groups["benefit"],groups[right])
        contrasts.append(dict(reporting=kind,left="benefit",right=right,difference=d,low=lo,high=hi))
    if kind == "own":
        base = groups["benefit"]
        assert res["calls"].sum() == 231 and round(base.loss.mean(), 3) == .115
        assert round(base.coverage.mean()*100,2) == 84.32

# A leave-one-policy-patient-out comparison refits both selectors on the same survivors.
stable = []
original = benefit(ev)
for person in sorted(policy.subject.unique()):
    pol = policy[policy.subject != person].reset_index(drop=True)
    b, g, _ = m.fit_gain(pol,ratio)
    rule = lambda x: m.benefit_calls(x,b,g,ratio)
    u = uncertainty_rule(pol, float(m.equal_person_weights(pol) @ rule(pol)))
    groups = []
    for f in (rule,u):
        c = cutoff(cal,f(cal),pq)
        calls = f(ev)
        groups.append(persons(ev,m.execute(ev,calls,c,pq,sq),"refit",pq))
    calls = rule(ev)
    d, lo, hi = difference(*groups)
    stable.append(dict(omitted=person,call=groups[0].call.mean(),uncertainty_call=groups[1].call.mean(),
                       jaccard=np.sum(calls & original)/np.sum(calls | original),loss=groups[0].loss.mean(),
                       difference=d,low=lo,high=hi))

# Match development call budgets by ranking the fitted gain; hash keys break within-cell ties.
# For full quality, selecting the original target recovers the original decision set.
def rank_rule(pol, rate, b, global_value):
    def ranks(x):
        score=np.array([b.get((min(3,int(q*4)),min(3,int(abs(2*p-1)*4))),global_value)
                        for q,p in zip(x.primary_quality,x.primary_probability)])
        tie=np.array([m.hash_score(k) for k in x.window_key])
        return score,tie
    s,t = ranks(pol)
    order=np.lexsort((-t,-s))
    k=int(np.argmin(abs(np.r_[0,np.cumsum(m.equal_person_weights(pol)[order])]-rate)))
    def apply(x):
        a,h=ranks(x)
        if k==0: return np.zeros(len(x),bool)
        if k==len(order): return np.ones(len(x),bool)
        j=order[k-1]
        if k == len(order) or s[order[k]] < s[j]: return a >= s[j]
        return (a>s[j]) | ((a==s[j]) & (h>=t[j]))
    return apply

for name in ("full","spectral"):
    ct,pol,cc,ee=[x.copy() for x in (train,policy,cal,ev)]
    if name=="spectral":
        for x in (ct,pol,cc,ee): x["primary_quality"]=x.spectral_quality
    threshold=m.person_quantile(ct.primary_quality,ct.subject)
    b,g,_=m.fit_gain(pol,ratio)
    rule=rank_rule(pol,target,b,g)
    c=cutoff(cc,rule(cc),threshold)
    if name == "full": assert np.array_equal(rule(ee),benefit(ev))
    gr, rs=save("matched_quality",name,ee,rule(ee),c,threshold)
    tables[-1]["development_call"]=float(m.equal_person_weights(pol)@rule(pol))
    tables[-1]["quality_threshold"]=threshold

for file, rows in [("routing",tables),("rhythm",detail),("paired",contrasts),("leave_one_out",stable)]:
    pd.DataFrame(rows).to_csv(out/(file+".csv"),index=False)
pd.concat(individuals,ignore_index=True).to_csv(out/"patient_endpoints.csv",index=False)
print(pd.DataFrame(contrasts).to_string(index=False))
print(pd.DataFrame(stable)[["call","jaccard","difference"]].agg(["min","max"]))
