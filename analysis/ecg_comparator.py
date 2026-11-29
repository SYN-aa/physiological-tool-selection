"""Explore ECG substitution versus fusion using the frozen VitalDB LR scores.

Usage: python ecg_comparator.py BASELINE_PROJECT OUTPUT_CSV
"""
import argparse
import ast
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def run(project, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    os.environ['MEP_OUTPUT_DIR'] = str(output.parent.resolve())
    sys.path.insert(0, str(project.resolve() / '05_Research_Code/MEP_Revision'))
    import mep_revision as m

    cache = pd.read_csv(m.FROZEN_CACHE)
    assert cache.window_key.is_unique and cache.groupby('subject').role.nunique().max() == 1
    cal, ev = [cache.loc[cache.role == role].reset_index(drop=True) for role in ('conformal', 'evaluation')]
    params = json.loads((m.SOURCE / '04_Results/P9_full_20261011_v1/af_afl_classical_full/policy.json').read_text())
    bins = {ast.literal_eval(key): val for key, val in params['bins'].items()}
    pq, sq = params['quality_threshold_primary'], params['quality_threshold_secondary']
    ref = m.quantile(cal.primary_probability.to_numpy(), cal.label.to_numpy())[0]
    label = ev.groupby('subject').label.first()
    assert label.value_counts().to_dict() == {0: 30, 1: 30}
    rng = np.random.default_rng(m.SEED)
    draws = np.column_stack([rng.choice(np.flatnonzero(label == y), (10000, 30)) for y in (0, 1)])

    def calls(frame, setting):
        if setting == 'all':
            return np.ones(len(frame), dtype=bool)
        return m.benefit_calls(frame, bins, params['global_gain'], params['latency_ratio'])

    def scores(frame, selected, branch):
        if branch == 'fusion':
            return m.execute(frame, selected, ref, pq, sq)['final']
        return np.where(selected, frame.secondary_probability, frame.primary_probability)

    rows = []
    for setting in ('sparse', 'all'):
        selected, cal_selected = calls(ev, setting), calls(cal, setting)
        if setting == 'sparse':
            assert selected.sum() == 231
        gate = np.where(selected, ev.secondary_quality >= sq, ev.primary_quality >= pq)
        paired = {}
        for branch in ('ecg', 'fusion'):
            p = scores(ev, selected, branch)
            cutoff = ref if setting == 'sparse' else m.quantile(scores(cal, cal_selected, branch), cal.label.to_numpy())[0]
            assert np.isfinite(p).all()
            pos, neg = (1 - p) <= cutoff, p <= cutoff
            report = (pos ^ neg) & gate
            wrong = report & (pos != ev.label.to_numpy())
            patient = pd.DataFrame(dict(subject=ev.subject, wrong=wrong, report=report,
                                        loss=wrong.astype(float) + 0.2 * ~report)).groupby('subject').mean()
            paired[branch] = patient.loss.loc[label.index].to_numpy()
            rows.append(dict(setting=setting, called_windows=int(selected.sum()), branch=branch,
                             cutoff_type='common_PPG' if setting == 'sparse' else 'own', cutoff=cutoff,
                             **patient.mean().to_dict()))
        delta = paired['ecg'] - paired['fusion']
        low, high = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        for row in rows[-2:]:
            row.update(ecg_minus_fusion=delta.mean(), paired_low=low, paired_high=high)
    pd.DataFrame(rows).to_csv(output, index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.project, args.output)
