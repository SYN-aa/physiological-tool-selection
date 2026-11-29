"""Exploratory extensions to the frozen v1.1.0 VitalDB replay.

Usage: python routing_audit.py PROJECT ANNOTATION_FILES OUTPUT
The original project supplies mep_revision.py, af_signal_cache.csv.gz and policy.json.
"""
import argparse
import ast
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def gain_boundary(group, target, bins, global_gain, model):
    def scores(frame):
        cells = zip(np.minimum(3, (4 * frame.primary_quality).astype(int)),
                    np.minimum(3, (4 * abs(2 * frame.primary_probability - 1)).astype(int)))
        return np.array([bins.get(key, global_gain) for key in cells])

    gain = scores(group)
    ties = np.array([model.hash_score(key) for key in group.window_key])
    order = np.lexsort((-ties, -gain))
    cumulative = np.r_[0, np.cumsum(model.equal_person_weights(group)[order])]
    k = int(np.argmin(abs(cumulative - target)))
    assert 0 < k < len(order)
    boundary = gain[order[k - 1]]
    whole_cell = gain[order[k]] < boundary

    def select(frame):
        values = scores(frame)
        if whole_cell:
            return values >= boundary
        hashes = np.array([model.hash_score(key) for key in frame.window_key])
        return (values > boundary) | ((values == boundary) & (hashes >= ties[order[k - 1]]))
    return select


def run(project, annotations, output):
    output.mkdir(parents=True, exist_ok=True)
    os.environ['MEP_OUTPUT_DIR'] = str(output.resolve())
    sys.path.insert(0, str(project.resolve() / '05_Research_Code/MEP_Revision'))
    import mep_revision as m
    cache = pd.read_csv(m.FROZEN_CACHE, dtype={'record': str})
    assert cache.window_key.is_unique and cache.groupby('subject').role.nunique().max() == 1
    assert np.isfinite(cache[['primary_probability','secondary_probability','primary_quality','secondary_quality']]).all().all()
    policy, cal, ev = [cache.loc[cache.role == role].reset_index(drop=True)
                       for role in ('policy', 'conformal', 'evaluation')]
    assert [g.subject.nunique() for g in (policy, cal, ev)] == [15, 15, 60]
    assert len(ev) == 5813 and ev.groupby('subject').label.nunique().max() == 1
    params = json.loads((m.SOURCE / '04_Results/P9_full_20261011_v1/af_afl_classical_full/policy.json').read_text())
    bins = {ast.literal_eval(key): val for key, val in params['bins'].items()}
    global_gain = params['global_gain']
    pq, sq = params['quality_threshold_primary'], params['quality_threshold_secondary']
    rng = np.random.default_rng(m.SEED)
    labels = ev.groupby('subject').label.first()
    assert labels.value_counts().to_dict() == {0: 30, 1: 30}
    draws = np.column_stack([rng.choice(np.flatnonzero(labels == y), (10000, 30)) for y in (0, 1)])

    def interval(values):
        values = values.loc[labels.index].to_numpy()
        return [values.mean(), *np.quantile(values[draws].mean(axis=1), [.025, .975])]

    def metrics(report, wrong):
        return pd.DataFrame(dict(report=report, wrong=wrong, loss=wrong + .2 * ~report),
                            index=ev.subject).groupby(level=0).mean()

    ref = m.quantile(cal.primary_probability.to_numpy(), cal.label.to_numpy())[0]
    orig = lambda x: m.benefit_calls(x, bins, global_gain, params['latency_ratio'])
    orig_target = m.equal_person_weights(policy) @ orig(policy)
    rows = []
    for setting, target in [('low', .02), ('original', orig_target), ('medium', .05), ('high', .10)]:
        gain = orig if setting == 'original' else gain_boundary(policy, target, bins, global_gain, m)
        _, boundary = m.select_rule(policy, 'uncertainty', target)
        uncertain = lambda x: m.select_rule(x, 'uncertainty', target, boundary=boundary)[0]
        for calibration in ('common', 'own'):
            row = dict(setting=setting, target=target, calibration=calibration)
            losses = []
            for name, rule in [('gain', gain), ('uncertainty', uncertain)]:
                calls = rule(ev)
                c = ref
                if calibration == 'own':
                    final = m.execute(cal, rule(cal), ref, pq, sq)['final']
                    c = m.quantile(final, cal.label.to_numpy())[0]
                res = m.execute(ev, calls, c, pq, sq)
                frame = metrics(res['report'], res['wrong'])
                row.update({name+'_'+k: v for k,v in frame.mean().items()})
                row[name+'_cal_cutoff'] = c
                row[name+'_evaluation_call'] = m.equal_person_weights(ev) @ calls
                row[name+'_policy_call'] = m.equal_person_weights(policy) @ rule(policy)
                losses.append(frame.loss)
            row['difference'], row['low'], row['high'] = interval(losses[0] - losses[1])
            rows.append(row)
    pd.DataFrame(rows).to_csv(output/'budget_comparisons.csv', index=False)

    calls = orig(ev)
    assert calls.sum() == 231
    joint = m.execute(ev, calls, ref, pq, sq)
    primary = m.execute(ev, np.zeros(len(ev), bool), ref, pq, sq)
    loss = {}
    states = []
    for fusion, ecg_gate in [(False,False),(True,False),(False,True),(True,True)]:
        sets = (joint if fusion else primary)['sets']
        gate = ev.primary_quality.to_numpy() >= pq
        if ecg_gate:
            gate[calls] = ev.secondary_quality.to_numpy()[calls] >= sq
        report = gate & np.isin(sets, [1,2])
        wrong = report & ((sets == 2) != ev.label.to_numpy())
        if fusion == ecg_gate:
            reference = joint if fusion else primary
            assert np.array_equal(report, reference['report']) and np.array_equal(wrong, reference['wrong'])
        frame = metrics(report, wrong)
        loss[fusion,ecg_gate] = frame.loss
        states.append(dict(fusion=fusion, ecg_gate=ecg_gate, **frame.mean().to_dict()))
    pd.DataFrame(states).to_csv(output/'component_states.csv', index=False)
    contrasts = {
        'fusion_only_minus_ppg': loss[1,0] - loss[0,0],
        'gate_only_minus_ppg': loss[0,1] - loss[0,0],
        'both_minus_ppg': loss[1,1] - loss[0,0],
        'interaction': loss[1,1] - loss[1,0] - loss[0,1] + loss[0,0]}
    pd.DataFrame([[name,*interval(d)] for name,d in contrasts.items()],
                 columns=['contrast','difference','low','high']).to_csv(output/'component_contrasts.csv',index=False)

    counts = []
    for record, group in ev.groupby('record'):
        beats = pd.read_csv(annotations / f'Annotation_file_{record}.csv').sort_values('time_second')
        times = beats.time_second.to_numpy()
        for row in group.itertuples():
            i, j = np.searchsorted(times,[row.start_seconds,row.end_seconds])
            codes = beats.rhythm_label.iloc[i:j].unique()
            assert len(codes) == 1 and codes[0] == ('AFIB/AFL' if row.label else 'N')
            counts.append((row.subject, codes[0]))
    by_code = pd.DataFrame(counts,columns=['subject','source_code']).groupby('source_code').subject
    by_code.agg(patients='nunique',windows='size').to_csv(output/'verified_labels.csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('project','annotations','output'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    run(args.project,args.annotations,args.output)
