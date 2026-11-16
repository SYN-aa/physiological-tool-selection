# Source data and acquisition references

This research package contains derived scientific materials, not third-party
raw physiological recordings. Acquire each source from its publisher and follow
its own access, citation, privacy and redistribution terms. These links do not
grant a new data licence. Keep the raw-data directory separate from results.

| Source and fixed release | Official acquisition reference | Research role |
|---|---|---|
| VitalDB Arrhythmia 1.0.0; VitalDB signals | https://physionet.org/content/vitaldb-arrhythmia/1.0.0/ ; https://doi.org/10.13026/axd6-wm13 ; https://vitaldb.net/ | Perioperative finger PPG/ECG AF/AFL versus annotated sinus rhythm; 60 evaluation patients, 30/class |
| PPG-DaLiA | https://doi.org/10.24432/C53890 | 15 development people for wrist HR reliability; independent ECG-derived HR reference |
| PPG-Sport; commit 79e6f81448ddc2d038b784e0c02c08cf75ea2719 | https://github.com/LaserHu/PPG-Sport ; descriptive paper https://doi.org/10.1145/3810216 | 29 evaluation people, two paired wrists, chest-ECG reference |
| GalaxyPPG 1.0.0 | https://doi.org/10.5281/zenodo.14635823 ; descriptive paper https://doi.org/10.1038/s41597-025-05152-z | Separate 23-person wrist evaluation with Polar H10 reference HR |
| WESAD | https://doi.org/10.24432/C57K5T | 15 development people; wrist PPG+ACC primary and wrist EDA secondary |
| Stress-Predict | https://doi.org/10.3390/s22218135 ; https://github.com/italha-d/Stress-Predict-Dataset | Main 30-person paired external experimental stress/non-stress evaluation |
| Wearable Device 1.0.1 | https://doi.org/10.13026/he0v-tf17 ; descriptive paper https://doi.org/10.1038/s41597-025-04845-9 | Separate supplementary V1/V2 protocols, 18/17 people |
| SHDB-AF 1.0.1 | https://physionet.org/content/shdb-af/1.0.1/ ; https://doi.org/10.13026/n6yq-fq90 | Long-record AF/AFL monitoring; 30 evaluation people, 32 records, 167 qualifying onsets |


## Data use and interpretation

The dataset release and its descriptive article have distinct identifiers. SHDB-AF 1.0.1 is identified by DOI 10.13026/n6yq-fq90. Source releases, qualified participant roles and analysis definitions are fixed by the supplied protocol and indices.

PPG-Sport's raw-signal redistribution licence has not been independently established. Its article licence is not substituted for a data licence. No raw physiological recordings are redistributed. Source-specific participants remain separate; repeated records or wrists do not increase the independent-person count. Cross-study civil-identity non-overlap is not independently established. Labels describe AF/AFL, HR reference error or experimental states rather than newly adjudicated clinical outcomes.

## Ethical statement

This study was a retrospective secondary analysis of publicly available physiological datasets released with de-identified participant codes. The analysis was confined to pre-existing recordings and their accompanying annotations; it involved no new participant recruitment, no intervention, and no additional physiological data collection. Because the work used only anonymised, non-identifiable data and involved no new interaction with participants, no separate institutional ethics approval or waiver was required for this secondary analysis.

The source datasets were collected and publicly released in accordance with the ethical principles of the Declaration of Helsinki and applicable local regulations. As documented in their respective release materials, the source studies obtained approval from their responsible institutional review boards, and written informed consent was either obtained from participants or formally waived in accordance with the applicable procedures.

All data used in this study were fully de-identified and cannot be linked back to individual participants. Consequently, no individual is identifiable in this manuscript, and consent for publication was not required.

## Code and access

The repository contains the software and qualification indices. The reproduction archives provide derived results and fitted settings.
