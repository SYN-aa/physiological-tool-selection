"""Participant-level descriptive AF reporting diagnostics from saved decisions.

No fitting, threshold selection, or execution changes. Run with Python and the
revision requirements; outputs are CSV/JSON, never manuscript layout files.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd

SEED = 20260921
REPLICATES = 10000


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(root):
    source = root / '06_Research_Results/MEP_Revision'
    out = root / '06_Research_Results/Publication_Diagnostics'
    out.mkdir(parents=True, exist_ok=True)
    predfile = source / 'strategy_predictions.csv.gz'
    personfile = source / 'person_endpoints.csv'
    w = pd.read_csv(predfile)
    p = pd.read_csv(personfile)
    chosen = ['original_quality', 'original_adaptive', 'uncertainty_matched']
    persons = []
    for name in chosen:
        g = w[w.strategy.eq(name)]
        assert len(g) == 5813 and not g.window_key.duplicated().any()
        for (subject, label), z in g.groupby(['subject', 'label']):
            report, wrong = float(z.report.mean()), float(z.wrong.mean())
            row = dict(strategy=name, subject=subject, label=int(label),
                       windows=len(z), report=report, wrong=wrong,
                       correct=report-wrong, abstain=1-report,
                       risk=wrong/report if report else np.nan,
                       loss=wrong+.2*(1-report), call=float(z.calls.mean()))
            assert 0 <= wrong <= report <= 1
            assert np.isclose(row['correct']+row['wrong']+row['abstain'], 1)
            old = p[p.strategy.eq(name) & p.subject.eq(subject)].iloc[0]
            for field in ['report', 'wrong', 'risk', 'loss', 'call']:
                assert np.isclose(row[field], old[field], atol=1e-12, equal_nan=True)
            persons.append(row)
    pp = pd.DataFrame(persons)
    pp.to_csv(out / 'af_class_person_endpoints.csv', index=False)
    rows = []
    fields = ['report', 'risk', 'wrong', 'correct', 'abstain', 'loss', 'call']
    for name in chosen:
        for label in [0, 1]:
            g = pp[pp.strategy.eq(name) & pp.label.eq(label)].sort_values('subject')
            assert len(g) == 30
            values = g[fields].to_numpy()
            rng = np.random.default_rng(SEED)
            sampled = values[rng.integers(0, 30, (REPLICATES, 30))]
            means = np.nanmean(sampled, axis=1)
            for j, field in enumerate(fields):
                low, high = np.nanquantile(means[:, j], [.025, .975])
                rows.append(dict(strategy=name, label=label, rhythm='N' if label == 0 else 'AF_AFL',
                                 metric=field, estimate=float(np.nanmean(values[:, j])),
                                 low=float(low), high=float(high), people=30,
                                 contributing_people=int(np.isfinite(values[:, j]).sum()),
                                 windows=int(g.windows.sum()), seed=SEED,
                                 bootstrap_replicates=REPLICATES, analysis='descriptive'))
    pd.DataFrame(rows).to_csv(out / 'af_class_reporting_CI.csv', index=False)

    q = w[w.strategy.eq('original_quality')].set_index('window_key')
    a = w[w.strategy.eq('original_adaptive')].set_index('window_key').loc[q.index]
    assert (a.subject == q.subject).all() and (a.label == q.label).all()
    calls = a.calls.to_numpy(dtype=bool)
    delta = a.wrong.to_numpy(dtype=float)+.2*(1-a.report.to_numpy(dtype=float))
    delta -= q.wrong.to_numpy(dtype=float)+.2*(1-q.report.to_numpy(dtype=float))
    assert np.allclose(a.final.to_numpy()[~calls], q.final.to_numpy()[~calls])
    d = pd.DataFrame(dict(subject=a.subject, label=a.label, total=delta,
                         called=delta*calls, uncalled=delta*(~calls)))
    # Each component uses ALL of that participant's windows as its denominator.
    person = d.groupby(['subject', 'label'], as_index=False)[['called', 'uncalled', 'total']].mean()
    assert np.allclose(person.called+person.uncalled, person.total)
    person.to_csv(out / 'af_call_path_loss_person.csv', index=False)
    fields = ['called', 'uncalled', 'total']
    class_arrays = [person[person.label.eq(k)].sort_values('subject')[fields].to_numpy() for k in [0, 1]]
    assert all(x.shape == (30, 3) for x in class_arrays)
    rng = np.random.default_rng(SEED)
    boot = sum(x[rng.integers(0, 30, (REPLICATES, 30))].mean(axis=1) for x in class_arrays)/2
    estimate = sum(x.mean(axis=0) for x in class_arrays)/2
    assert np.allclose(boot[:, 0]+boot[:, 1], boot[:, 2])
    expected = float(p[p.strategy.eq('original_adaptive')].loss.mean()-p[p.strategy.eq('original_quality')].loss.mean())
    assert abs(estimate[2]-expected) < 1e-12
    decomp = []
    for j, field in enumerate(fields):
        low, high = np.quantile(boot[:, j], [.025, .975])
        decomp.append(dict(component=field, estimate=float(estimate[j]), low=float(low), high=float(high),
                           people=60, bootstrap_replicates=REPLICATES, seed=SEED,
                           denominator='all windows within participant; equal rhythm-class weights',
                           analysis='descriptive paired decomposition; not causal attribution'))
    pd.DataFrame(decomp).to_csv(out / 'af_call_path_loss_CI.csv', index=False)

    eligibility = (root if (root / '02_Code').is_dir() else root / '05_Research_Code/Original_Project') / '03_Data/qualified_indices/P3/subject_eligibility.csv'
    elig = pd.read_csv(eligibility)
    flow = elig.groupby(['label', 'eligible', 'exclusion_reason'], dropna=False).size().reset_index(name='people')
    flow.to_csv(out / 'af_candidate_flow.csv', index=False)
    summary = pd.read_csv(source / 'strategy_summary_CI.csv').set_index('strategy')
    endpoint_checks = []
    for name, g in p.groupby('strategy'):
        for field in ['loss', 'report', 'risk', 'call', 'cost', 'coverage', 'wrong']:
            expected = float(g[field].mean())
            actual = float(summary.loc[name, field])
            assert np.isclose(actual, expected, atol=1e-12, equal_nan=True)
            endpoint_checks.append(dict(strategy=name, metric=field, difference=actual-expected))
    audit = dict(all_passed=True, immutable_inputs={str(x.relative_to(root)):sha(x) for x in [predfile, personfile, eligibility]},
                 strategies_verified=int(p.strategy.nunique()), scalar_identities_checked=len(endpoint_checks),
                 paired_windows=len(a), called_windows=int(calls.sum()), uncalled_windows=int((~calls).sum()),
                 uncalled_changed_reporting=int((a.report.to_numpy()[~calls] != q.report.to_numpy()[~calls]).sum()),
                 actual_pooled_call_fraction=float(calls.mean()), participant_mean_call_fraction=float(summary.loc['original_adaptive', 'call']),
                 loss_decomposition=decomp, base_models_or_calls_changed=False,
                 bootstrap_note='Fixed fitted models and calibration; evaluation participants resampled within rhythm class. No coverage repair or model selection.',
                 interpretation='Components sum by construction; neither isolates an ECG causal effect, since reporting calibration is strategy-specific.')
    (out / 'reporting_diagnostics_checks.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(audit, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--project-root', type=Path, default=Path(__file__).resolve().parents[2])
    main(parser.parse_args().project_root.resolve())
