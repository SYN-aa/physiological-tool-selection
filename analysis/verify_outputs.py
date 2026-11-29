"""Check published operating points, coverage, loss decomposition and new output relationships."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

p=argparse.ArgumentParser()
p.add_argument("baseline",type=Path,help="Fresh output of the original 35-strategy replay")
p.add_argument("results",type=Path,help="Output of reanalyse.py")
a=p.parse_args()
w=pd.read_csv(a.baseline/"strategy_predictions.csv.gz")
q=w[w.strategy.eq("original_quality")].set_index("window_key").sort_index()
b=w[w.strategy.eq("original_adaptive")].set_index("window_key").loc[q.index]
assert len(b)==5813 and b.subject.nunique()==60 and b.calls.sum()==231
loss=lambda x:x.wrong.astype(float)+.2*(~x.report)
d=loss(b)-loss(q)
components=[d.where(b.calls,0).groupby(b.subject).mean().mean(),d.where(~b.calls,0).groupby(b.subject).mean().mean()]
np.testing.assert_allclose(components,[-.0071150077562714,-.0070345203212532],atol=1e-8)
assert ((b.report!=q.report)&~b.calls).sum()==157
parts=b.groupby(["subject","label"]).agg(report=("report","mean"),wrong=("wrong","mean"),call=("calls","mean"),coverage=("covered","mean"))
risk=(parts.wrong/parts.report).mean()
np.testing.assert_allclose([parts.report.mean(),risk,parts.call.mean(),parts.coverage.mean()],[.8133,.1070,.0439,.8432],atol=.00005)
np.testing.assert_allclose(parts.groupby("label").coverage.mean(),[.8747,.8117],atol=.00005)
summary=pd.read_csv(a.baseline/"strategy_summary_CI.csv")
assert len(summary)==35 and len(pd.read_csv(a.results/"leave_one_out.csv"))==15
summary=summary.set_index("strategy")
routing=pd.read_csv(a.results/"routing.csv").set_index(["analysis","rule"])
for new,base in [("benefit","original_adaptive"),("PPG","original_quality"),("uncertainty","uncertainty_matched")]:
    cols=["loss","report","call","wrong","coverage","cost"]
    np.testing.assert_allclose(routing.loc[("own",new),cols].astype(float),summary.loc[base,cols].astype(float),atol=1e-12)
rh=pd.read_csv(a.results/"rhythm.csv")
np.testing.assert_allclose(rh.correct+rh.wrong+rh.withheld,1)
if (a.results/"mimic_records.csv").exists():
    m=pd.read_csv(a.results/"mimic_records.csv")
    m=m[m.rule=="benefit"]
    assert len(m)==35 and m.eligible.sum()==4083 and m.total_blocks.sum()==4200
    assert (m.disposition=="correct").sum()==34 and (m.disposition=="withheld").sum()==1
print("Passed 35-strategy replay, published denominators, class coverage, path contributions and new summaries.")
