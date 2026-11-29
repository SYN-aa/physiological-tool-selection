# Additional analysis data dictionary

The twelve CSV files under `analysis/results` are frozen numerical outputs from Supplementary Analysis v1.2. Independent patients or source recordings are identified by provider research keys. Rates are fractions unless the field name specifies a different unit. Patient means weight people equally. A pooled window fraction and a mean of patient fractions have different denominators.

| File | Contents |
|---|---|
| `routing.csv` | Common-cutoff and strategy-specific-cutoff outcomes, quality matching, losses, calls and reporting |
| `paired.csv` | Mean paired patient loss differences and 95% patient-bootstrap bounds |
| `rhythm.csv` | Rhythm-specific outcomes under the listed rule and threshold setting |
| `patient_endpoints.csv` | Per-patient endpoints underlying the aggregate additional comparisons |
| `leave_one_out.csv` | Policy-patient omission, call overlap and paired loss changes |
| `mimic_records.csv` | Eligible blocks, ECG calls, reports and recording-level decisions |
| `mimic_summary.csv` | Grouped recording-level disposition and mean call/report rates |
| `audit/budget_comparisons.csv` | Matched-development-budget comparisons and empirical ECG call rates |
| `audit/component_states.csv` | Fusion and execution-gate combinations at the shared reporting cutoff |
| `audit/component_contrasts.csv` | Paired loss contrasts for routing components |
| `audit/verified_labels.csv` | Source rhythm-code counts in the 60-person evaluation population |
| `audit/ecg_comparator.csv` | ECG substitution versus fusion on fixed ECG calls |

`wrong` uses all eligible windows. `risk` uses reported windows. `report` is the report fraction, and `withheld` its complement. Loss equals `wrong + 0.2 * withheld`. Normalized cost units represent computation accounting. A missing conditional risk remains undefined. `label=0` denotes sinus rhythm and `label=1` the combined AF/AFL reference category. `primary_pass` evaluates the PPG quality gate, while `gate_pass` evaluates the executed path.

In `paired.csv`, a negative `difference` favours the left strategy. Bounds `low` and `high` are pointwise 95% patient-bootstrap intervals. The fixed random seed is 20260921. The scripts preserve source-specific aggregation and patient roles. A MIMIC recording's tied or empty vote is withheld. Recording dispositions use records as their denominator.

The figure input copies at `figures/figure3` match `paired.csv` and `audit/component_contrasts.csv`. The original P10 table dictionary is retained as `docs/DATA_DICTIONARY.md`.
