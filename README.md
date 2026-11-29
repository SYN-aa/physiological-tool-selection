# PPG-guided selective ECG processing

Supporting research code and derived data for **PPG-guided selective ECG processing for perioperative classification of atrial fibrillation/flutter versus sinus rhythm**, by Yuna Shan, Jun Guo and Hao Zhao. Correspondence is junguo0407@cuit.edu.cn. The package is prepared for GitHub release **v1.2.0**, combining the baseline v1.1.0 computations with Supplementary Analysis v1.2.

## Package contents

| Location | Supporting materials |
|---|---|
| `02_Code/` | Signal processing, training, inference and statistical-analysis code |
| `03_Data/qualified_indices.zip` | Frozen participant, record and window eligibility indices |
| `05_Research_Code/MEP_Revision/` | Frozen-model replay and supporting diagnostics |
| `analysis/` | Five additional analysis/verification programs, twelve result CSVs and provenance |
| `reproduction/MEP_AF_Replay.zip` | Frozen AF probabilities, original decisions and replay diagnostics |
| `reproduction/MEP_Fitted_Models.zip` | Trained checkpoints, policy parameters and calibration settings |
| `reproduction/MEP_Derived_Data.zip` | Participant-level and aggregate statistical tables |
| `figures/` | Figure source data, the Figure 3 plotting program and a map to the paper's figures |
| `docs/` | Source access routes, data dictionaries and reproduction commands |
| `tools/verify_package.py` | SHA-256 inventory check |

The primary evaluation uses 60 held-out VitalDB patients and 5,813 eligible 10-second windows. ECG calls average 4.39% across patients, corresponding to 231 pooled calls. The MIMIC PERform AF replay uses 19 AF and 16 non-AF recordings. That cohort had previously informed development or early comparisons, and its results describe transfer at recording level.

## Reproduction

Follow [REPRODUCTION_GITHUB.md](docs/REPRODUCTION_GITHUB.md) from the repository root with Python 3.13.9 and the pinned analysis dependencies. The commands extract the three complementary baseline archives, replay 35 frozen-model settings, reproduce the added comparisons, and verify their scientific endpoints. The source-label audit and MIMIC replay use separately downloaded provider files.

[DATA_SOURCES.md](docs/DATA_SOURCES.md) identifies the source recordings and terms. [DATA_LAYOUT.md](docs/DATA_LAYOUT.md) and [REPRODUCTION.md](docs/REPRODUCTION.md) describe the full waveform-based pipelines and their recorded environment.

Figure source tables are in `figures/source_data/`. The map [FIGURE_DATA_MAP.csv](figures/FIGURE_DATA_MAP.csv) links the seven main and twelve supplementary figures to standalone tables or archive members. The `!` separator identifies a member inside a ZIP. Rebuild Figure 3 with `python figures/figure3/draw_figure3.py`; its input tables match the archived paired contrasts.

## Access and citation

Source recordings remain available through their providers under the terms in [DATA_SOURCES.md](docs/DATA_SOURCES.md). Software rights status and third-party notices are documented in [LICENSE_STATUS.md](LICENSE_STATUS.md).

Use the versioned release URL and `CITATION.cff` to cite the exact supporting package. [Baseline v1.1.0](https://github.com/SYN-aa/physiological-tool-selection/releases/tag/v1.1.0) identifies the original public computations. Before documentation updates, its 76 files were checked against commit `155791c7e4ff12ab8d143500ff3fe2601e5a6c12`. Scientific code and frozen input bytes retain that provenance. The current file inventory is `PUBLICATION_MANIFEST.json`.
