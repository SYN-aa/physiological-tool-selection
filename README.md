# Physiological Tool Selection

Research software for *Quality-aware selective ECG processing and reporting for physiological monitoring*. The software evaluates when to process ECG recorded alongside PPG and when to report a rhythm decision. It also supports the heart-rate, experimental stress and continuous ECG analyses reported in the manuscript.

| Location | Contents |
|---|---|
| `02_Code` | Signal processing, classifiers, conditional ECG processing, reporting, monitoring, participant-level statistics and tests |
| `03_Data/qualified_indices.zip` | Fixed participant, record and window qualification indices |
| `05_Research_Code/MEP_Revision` | AF/AFL trigger comparisons, component analyses, reporting diagnostics and operating-point tables |
| `reproduction/MEP_AF_Replay.zip` | Saved AF probabilities and decisions, reference predictions and diagnostics |
| `reproduction/MEP_Derived_Data.zip` | Participant-level and aggregate statistical tables |
| `reproduction/MEP_Fitted_Models.zip` | 16 fitted checkpoints across eight task and model-family runs, with policy and calibration settings |
| `figures/MEP_Figures_EN.zip` | 11 manuscript figures and seven supplementary figures, source tables and figure provenance |
| `docs` | Source releases, data layout, full-run commands and table definitions |

## Reproduce the saved-result analyses

The [reproduction guide](05_Research_Code/MEP_Revision/REPRODUCTION_EN.md) gives the extraction and execution commands. It uses Python 3.13.9 with the pinned analysis dependencies and the supplied probability and decision records. The commands reproduce the 35 AF/AFL strategy settings, coverage and reporting diagnostics, and the AF/AFL and SHDB-AF operating-point tables.

## Run the waveform pipelines

Use the recorded Python 3.12.4 CPU environment and dependency pins. Acquire the [source recordings](docs/DATA_SOURCES.md) and prepare the files using the [source-data layout](docs/DATA_LAYOUT.md). VitalDB uses qualified native-rate paired-window NPZ files. The [full reproduction guide](docs/REPRODUCTION.md) describes the full-run and statistical commands. The source providers distribute the original recordings.

For citation, use the tag of the release used for the analysis. See [citation metadata](CITATION.cff) and [software and data reuse terms](LICENSE_STATUS.md).
