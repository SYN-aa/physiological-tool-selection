# Reproduce this GitHub release

Run all commands from the repository root. Use Python 3.13.9 with the dependency versions in `05_Research_Code/MEP_Revision/requirements_revision.txt`. The commands use repository-relative paths. Keep `MEP_SOURCE_ROOT`, `MEP_OUTPUT_DIR` and `MEP_REBUILD_CACHE` unset for this default workflow.

## Extract the frozen baseline

```text
python -m pip install -r 05_Research_Code/MEP_Revision/requirements_revision.txt
python -m zipfile -e 03_Data/qualified_indices.zip 03_Data/qualified_indices
python -m zipfile -e reproduction/MEP_AF_Replay.zip .
python -m zipfile -e reproduction/MEP_Derived_Data.zip .
python -m zipfile -e reproduction/MEP_Fitted_Models.zip .
```

The AF replay archive supplies the frozen probability cache and original prediction records. The fitted-model archive supplies the policy settings and checkpoints at `04_Results/P9_full_20261011_v1`. The derived archive supplies the other task summaries. These archives have complementary contents. Extract each once into a clean checkout.

## Reproduce the primary analysis and additional comparisons

```text
python -B -m pytest -q -p no:cacheprovider 05_Research_Code/MEP_Revision/test_mep_revision.py 02_Code/P10_statistical_analysis/test_statistical_core.py
python -B 05_Research_Code/MEP_Revision/mep_revision.py
python -B analysis/reanalyse.py . reproduced/additional
python -B analysis/ecg_comparator.py . reproduced/additional/audit/ecg_comparator.csv
python -B analysis/verify_outputs.py 06_Research_Results/Reproduction_Run reproduced/additional
```

The baseline program writes 35 frozen-model settings to `06_Research_Results/Reproduction_Run`. The additional programs write to `reproduced/additional`. Compare these outputs numerically with `analysis/results` using the column definitions in [the additional data dictionary](ADDITIONAL_DATA_DICTIONARY.md). Different CSV serialization can preserve the same numerical values.

## Reproduce the source-label audit and budget comparisons

Download VitalDB Arrhythmia v1.0.0 and identify its `Annotation_Files` directory. In the following command, replace `ANNOTATION_FILES` with that local directory.

```text
python -B analysis/routing_audit.py . ANNOTATION_FILES reproduced/audit
```

Compare its four CSVs with `analysis/results/audit`. `verified_labels.csv` checks the source rhythm codes, and the remaining tables describe matched-budget settings and routing components.

## Reproduce the descriptive MIMIC replay

Acquire the AF and non-AF CSV archives from MIMIC PERform Datasets v2.0. Their source MD5 checksums are `df323c2be9db41589b5011ac9efb54ca` and `84d5ad5e9fe94e83b40d6dbd36e4210e`. Unpack them in `DATA_ROOT`, retaining the directories `mimic_perform_af_csv` and `mimic_perform_non_af_csv`. Keep each CSV beside its `_fix.txt` metadata file.

```text
python -B analysis/mimic_replay.py . DATA_ROOT reproduced/mimic
```

Compare `mimic_records.csv` and `mimic_summary.csv` with `analysis/results`. The replay transfers frozen classifiers, routing rules and reporting cutoffs. That cohort's documented development exposure determines its interpretation.

## Rebuild baseline figures and diagnostic tables

Figure source tables are in `figures/source_data`, with current numbering and archive locations in `figures/FIGURE_DATA_MAP.csv`. Regenerate Figure 3 with `python figures/figure3/draw_figure3.py`. Baseline diagnostic commands are retained in `05_Research_Code/MEP_Revision/REPRODUCTION_EN.md`. Full waveform retraining uses `docs/REPRODUCTION.md` and requires separately acquired source data.
