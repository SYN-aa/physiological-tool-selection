# Physiological monitoring: scientific implementation

This package implements the manuscript's fixed signal-processing, modelling, reporting and monitoring rules. The protocol and result manifests identify all allocations and inputs.

## Files and scientific roles

| Location | Role |
| --- | --- |
| `config/` | Protocol, participant assignments, monitoring-record roles and recorded environment |
| `pmtools/protocol.py` | Exact input checksums and participant-role enforcement |
| `pmtools/adapters.py`, `schema.py` | Source window readers, declared units and reference/runtime separation |
| `pmtools/signals.py` | Within-window resampling, filtering, features, quality and CNN inputs |
| `pmtools/models.py`, `full_training.py` | Participant-weighted logistic regression and CPU CNN fitting with participant-disjoint folds |
| `pmtools/safety.py` | Quality gates, strategy-specific conformal sets, integer budgets and conditional secondary calls |
| `pmtools/monitoring.py`, `full_monitor.py` | BOCPD, acquisition cadence, policy thresholds, event matching and exposure evaluation |
| `pmtools/statistics.py` | Participant aggregation, paired wrists, cluster bootstrap intervals and undefined-result handling |
| `pmtools/profiling.py`, `persistence.py` | Policy-only timing and versioned model persistence |
| `scripts/run_full.py`, `scripts/run_quick.py` | Full and smoke experiment entry points |
| `scripts/validate_dataset.py` | Read-only source-data inspection |
| `tests/` | Scientific regression and synthetic/integration contract tests |

## Environment and verification

Use Python 3.12 and the pinned requirements. Install the matching CPU PyTorch build where recorded timing reproduction is intended. Dependency upgrades or different hardware are not validated against those timings.

From this directory:

```powershell
python -B -m pytest -q -p no:cacheprovider
python -B scripts/validate_dataset.py --data-root D:/physiology_data --source WESAD --role train --max-people 1 --output D:/review_scratch/schema_check_new.json
```

Use a dedicated temporary directory for pytest: `--basetemp` may be cleaned and must never point to source data, models, results or the project root. Actual source readers use the explicit `--data-root` and source-relative paths. Source access is controlled by the explicit data-root argument. Acquire raw recordings separately under the providers' conditions. Only load trusted PKL/joblib files, which can execute code when loaded. VitalDB needs the already qualified paired-window NPZ intermediates described in the root reproduction guide.

## Definitions and interpretation

- Rhythm classification is combined AF/AFL versus annotated sinus rhythm, not pure AF versus healthy controls. VitalDB is perioperative finger sensing, not external wrist validation.
- For DaLiA, reference segment `k` covers `[2k,2k+8)` seconds. The main reference is the median finite value whose centre `2k+4` falls in the completed 10-second window. Check all 15 participants' label support against duration. Do not optimize reference alignment against PPG predictions.
- PPG-Sport's 29 participants retain paired wrists within participant/time. GalaxyPPG's 23 participants remain separate. Cross-study identity non-overlap is a provenance assumption.
- WESAD label 2 maps to stress; 1/3/4 map to non-stress. Other, mixed and boundary-crossing windows are excluded. Stress-Predict is the main 30-person external task-state evaluation; Wearable Device protocols with 18/17 people remain supplementary. Segments inherit participant roles but recording gaps are not concatenated.
- SHDB records inherit participant roles; conflicting duplicate records `005/020` are excluded. Unknown reference intervals neither delete signal time nor reset the online controller.
- Preserve declared source units. WFDB gain/baseline converts the fixed SHDB ECG1 lead to mV. EDA uses documented microSiemens. Unknown units raise errors; normalization does not create physical units.
- Forward-backward filtering runs after a 10-second window completes. Decision time includes measured computation; this is not zero-latency streaming filtering.
- CNN EDA scaling is fitted within each training-participant CV fold, then refitted on all training participants. BVP/ECG use window MAD scaling. Do not normalize all participants before CV.
- Planner fitting uses only policy participants. Calling sees primary probability/quality and integer remaining budget, not evaluation truth or unacquired secondary evidence. The secondary callback runs after the decision. A failed paid call leads to abstention without a refund; low primary quality does not veto secondary rescue.
- Calibrate separately by executed strategy, budget and duration. Primary/fusion paths use one strategy-calibration distribution; classification keys are `(strategy, budget in integer hundredths, 10)`. Incompatible objects are rejected.
- ECG/chest-reference HR replacement is an offline information upper bound. Physical acquisition latency is unknown, not measured as zero.
- BOCPD uses Gaussian Normal-Inverse-Gamma prediction, caps run length at 256 and renormalizes retained posterior mass. The earliest trigger is the sixth valid tick. A change starts six fast ticks before returning to the 30-second processing schedule.
- Policy thresholds enforce a 5% non-target positive-decision cap separately for fixed/adaptive strategies. Keep failure to meet the 90% target-detection objective. The cap is not an evaluation FAR/h bound. Abstention never removes negative exposure.
- Match events/alarms one to one within native records using half-open intervals. Zero alarms, all abstention, single-class AUROC and no negative exposure do not become successful zero-error results.
- Participants are statistical sampling units; windows, records and wrists are not new people. Keep source strata and undefined values. Empirical conformal coverage under dependence/shift is not clinical safety evidence.

The full experiment guide is README_P9.md. The repository README links to the data sources and reuse terms.
