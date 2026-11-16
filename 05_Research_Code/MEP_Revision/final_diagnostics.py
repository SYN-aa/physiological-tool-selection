"""Descriptive AF diagnostics from frozen outputs; no fitting or threshold search.

Run from any directory with the revision requirements installed. All intervals
resample people, with class stratification for the balanced overall estimand.
The pooled-window ratio uses the same resampled clusters and their lengths.
These are retrospective descriptive diagnostics, not a new primary test family.
"""
from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / '06_Research_Results/MEP_Revision'
OUTPUT = ROOT / '06_Research_Results/Final_Diagnostics'
SEED = 20260921
B = 10000

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run():
    OUTPUT.mkdir(exist_ok=True)
    cache = pd.read_csv(INPUT / 'af_signal_cache.csv.gz')
    predictions = pd.read_csv(INPUT / 'strategy_predictions.csv.gz')
    original_person = pd.read_csv(INPUT / 'person_endpoints.csv')
    summary = pd.read_csv(INPUT / 'strategy_summary_CI.csv').set_index('strategy')
    assert len(cache) == 15822 and cache.subject.nunique() == 161
    assert cache.window_key.is_unique
    assert cache.groupby('subject').role.nunique().eq(1).all()
    assert cache.groupby('subject').label.nunique().eq(1).all()
    cohort = cache.groupby(['role', 'label']).agg(people=('subject','nunique'), records=('record','nunique'), windows=('window_key','size')).reset_index()
    totals = cache.groupby('role').agg(people=('subject','nunique'), records=('record','nunique'), windows=('window_key','size')).reset_index()
    cohort.to_csv(OUTPUT / 'af_role_class_support.csv', index=False)
    totals.to_csv(OUTPUT / 'af_role_totals.csv', index=False)
    evaluation = cache[cache.role.eq('evaluation')]
    assert evaluation.subject.nunique() == 60 and len(evaluation) == 5813
    assert len(predictions) == 5813 * summary.shape[0]
    assert not predictions.duplicated(['strategy','window_key']).any()
    joined = predictions.merge(evaluation[['window_key','role']], on='window_key', validate='many_to_one')
    assert len(joined) == len(predictions)

    people = predictions.groupby(['strategy','label','subject'], sort=True).agg(
        windows=('covered','size'), covered=('covered','sum'), coverage=('covered','mean'),
        report=('report','mean'), call=('calls','mean')).reset_index()
    ref = original_person[['strategy','subject','coverage','report','call']]
    check = people.merge(ref, on=['strategy','subject'], suffixes=('_new','_saved'), validate='one_to_one')
    differences = {}
    for metric in ['coverage','report','call']:
        differences[metric] = float((check[metric+'_new']-check[metric+'_saved']).abs().max())
        assert differences[metric] < 1e-12, (metric,differences[metric])
    people.to_csv(OUTPUT / 'af_person_coverage_support.csv', index=False)

    ids = sorted(evaluation.subject.unique())
    label_map = evaluation.groupby('subject').label.first()
    neg = np.array([j for j,s in enumerate(ids) if label_map[s] == 0])
    pos = np.array([j for j,s in enumerate(ids) if label_map[s] == 1])
    rng = np.random.default_rng(SEED)
    neg_draw = rng.choice(neg, size=(B, len(neg)), replace=True)
    pos_draw = rng.choice(pos, size=(B, len(pos)), replace=True)
    draws = np.concatenate([neg_draw,pos_draw], axis=1)
    rows=[]
    chosen=['original_quality','original_fixed_fusion','original_adaptive','uncertainty_matched','quality_matched','random_matched']
    for name in chosen:
        g = people[people.strategy.eq(name)].set_index('subject').loc[ids]
        v = g.coverage.to_numpy()
        for group, ix, dd in [('N',neg,neg_draw),('AF_AFL',pos,pos_draw),('balanced_all',np.arange(60),draws)]:
            boot=v[dd].mean(axis=1)
            rows.append(dict(strategy=name,group=group,estimand='person_macro',people=len(ix),windows=int(g.windows.to_numpy()[ix].sum()),estimate=float(v[ix].mean()),low=float(np.quantile(boot,.025)),high=float(np.quantile(boot,.975)),bootstrap_replicates=B))
        hits, sizes = g.covered.to_numpy(), g.windows.to_numpy()
        boot = hits[draws].sum(axis=1)/sizes[draws].sum(axis=1)
        rows.append(dict(strategy=name,group='all',estimand='pooled_window',people=60,windows=int(sizes.sum()),estimate=float(hits.sum()/sizes.sum()),low=float(np.quantile(boot,.025)),high=float(np.quantile(boot,.975)),bootstrap_replicates=B))
        balanced = float(v.mean())
        assert abs(balanced-summary.loc[name,'coverage']) < 1e-12
    coverage = pd.DataFrame(rows)
    coverage.to_csv(OUTPUT / 'af_coverage_diagnostics_CI.csv', index=False)
    for name in summary.index:
        g=predictions[predictions.strategy.eq(name)]
        assert len(g)==5813 and g.subject.nunique()==60
        if name!='original_attempt':
            expected=1.15+3.05*g.calls.astype(float)
            assert np.allclose(expected,g.cost,rtol=0,atol=1e-12)
            assert g.cost.max() <= 4.20+1e-12
    # Removing conformal rejection changes reporting only, not calls/cost.
    base=predictions[predictions.strategy.eq('original_adaptive')].set_index('window_key').sort_index()
    direct=predictions[predictions.strategy.eq('ablate_no_conformal')].set_index('window_key').sort_index()
    assert base.calls.equals(direct.calls) and base.cost.equals(direct.cost)
    result={'date':'2026-11-08','seed':SEED,'bootstrap_replicates':B,
        'analysis':'retrospective descriptive, fixed models and thresholds',
        'af_total_people':161,'af_total_records':164,'af_total_windows':len(cache),
        'evaluation_people':60,'evaluation_windows':5813,'strategies':len(summary),
        'maximum_saved_person_metric_difference':differences,
        'all_35_configuration_budgets_verified':True,
        'identical_call_cost_for_reporting_ablation':True,
        'source_sha256':{f:sha(INPUT/f) for f in ['af_signal_cache.csv.gz','strategy_predictions.csv.gz','person_endpoints.csv','strategy_summary_CI.csv']}}
    (OUTPUT / 'diagnostic_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'validation':'passed','strategies':len(summary),'coverage':coverage[coverage.strategy.eq('original_adaptive')].to_dict('records')}))

if __name__=='__main__':
    run()
