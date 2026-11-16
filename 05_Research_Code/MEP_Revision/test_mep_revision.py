import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent))
from mep_revision import select_rule,quantile,execute,person_metrics,person_quantile,benefit_calls

def frame():
    return pd.DataFrame(dict(subject=['a','a','b','b'],window_key=['a1','a2','b1','b2'],
        primary_probability=[.1,.4,.6,.9],primary_quality=[.1,.4,.6,.9],
        secondary_probability=[.8,.8,.2,.2],secondary_quality=[.9]*4,label=[0,0,1,1]))

def test_trigger_ignores_secondary_and_truth():
    f=frame()
    for k in ['uncertainty','quality','random']:
        a,b=select_rule(f,k,.5)
        g=f.copy();g['label']=1-g.label;g['secondary_probability']=np.nan;g['secondary_quality']=0
        c,_=select_rule(g,k,.5,boundary=b)
        assert np.array_equal(a,c)

def test_target_endpoints_and_permutation():
    f=frame()
    for k in ['uncertainty','quality','random']:
        assert not select_rule(f,k,0)[0].any()
        assert select_rule(f,k,1)[0].all()
        a,b=select_rule(f,k,.5)
        g=f.iloc[::-1].reset_index(drop=True);c,_=select_rule(g,k,.5,boundary=b)
        assert set(f.window_key[a])==set(g.window_key[c])

def test_ties_are_deterministic():
    f=frame();f['primary_probability']=.5
    a,b=select_rule(f,'uncertainty',.5);assert a.sum()==2
    assert np.array_equal(a,select_rule(f,'uncertainty',.5,boundary=b)[0])

def test_quantile_insufficient_people_windows():
    assert quantile(np.array([.1,.2,.3]),np.array([0,0,1]))[0]==float('inf')

def test_secondary_rescue_and_cost():
    f=frame();f['primary_quality']=0
    r=execute(f,np.ones(4,bool),1,.5,.5,no_conformal=True)
    assert r['report'].all() and np.all(r['cost']==4.2)

def test_secondary_failure_paid_and_abstained():
    f=frame();f.loc[0,'secondary_probability']=np.nan
    r=execute(f,np.ones(4,bool),1,.5,.5)
    assert not r['report'][0] and r['cost'][0]==4.2 and r['calls'][0]

def test_no_call_and_primary_unavailability():
    f=frame();f.loc[0,'primary_probability']=np.nan
    r=execute(f,np.ones(4,bool),1,.5,.5)
    assert not r['calls'][0] and not r['report'][0] and r['cost'][0]==0
    assert np.all(execute(f,np.zeros(4,bool),1,.5,.5)['cost'][1:]==1.15)

def test_conformal_ablation_preserves_quality():
    f=frame();r=execute(f,np.zeros(4,bool),1,.5,.5,no_conformal=True)
    assert np.array_equal(r['report'],np.array([False,False,True,True]))

def test_no_report_risk_is_undefined():
    f=frame();r=execute(f,np.zeros(4,bool),1,1,.5)
    m=person_metrics(f,r,'test');assert m.risk.isna().all() and np.all(m.loss==.2)

def test_equal_person_quantile():
    # One participant's many windows must not overwhelm the other participant.
    assert person_quantile([0,0,0,1],['a','a','a','b'],.75)==1

def test_strict_gain_tie_does_not_call():
    f=frame();r=benefit_calls(f,{},.02*3.05,1)
    assert not r.any()
