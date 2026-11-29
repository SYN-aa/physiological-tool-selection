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
| MIMIC PERform AF/non-AF, MIMIC PERform Datasets 2.0 | https://doi.org/10.5281/zenodo.15906524 ; https://ppg-beats.readthedocs.io/en/latest/datasets/mimic_perform_af/ | Descriptive ICU replay, 19 AF and 16 non-AF recordings; cohort previously used during development or early comparisons |


## Data use and interpretation

The dataset release and its descriptive article have distinct identifiers. SHDB-AF 1.0.1 is identified by DOI 10.13026/n6yq-fq90. Source releases, qualified participant roles and analysis definitions are fixed by the supplied protocol and indices.

PPG-Sport's raw-signal redistribution licence has not been independently established. Its article licence is not substituted for a data licence. No raw physiological recordings are redistributed. Source-specific participants remain separate; repeated records or wrists do not increase the independent-person count. Cross-study civil-identity non-overlap is not independently established. Labels describe AF/AFL, HR reference error or experimental states rather than newly adjudicated clinical outcomes.

## Ethical statement

This study was a retrospective secondary analysis of publicly available physiological datasets released with de-identified participant codes. The analysis was confined to pre-existing recordings and their accompanying annotations; it involved no new participant recruitment, no intervention, and no additional physiological data collection. Because the work used only anonymised, non-identifiable data and involved no new interaction with participants, no separate institutional ethics approval or waiver was required for this secondary analysis.

The source datasets were collected and publicly released in accordance with the ethical principles of the Declaration of Helsinki and applicable local regulations. As documented in their respective release materials, the source studies obtained approval from their responsible institutional review boards, and written informed consent was either obtained from participants or formally waived in accordance with the applicable procedures.

All data used in this study were fully de-identified and cannot be linked back to individual participants. Consequently, no individual is identifiable in this manuscript, and consent for publication was not required.

## Code and access

The repository contains the software and qualification indices. The reproduction archives provide derived results and fitted settings.


## Provider-specific reuse conditions

VitalDB 1.0.0 waveforms (https://doi.org/10.13026/czw8-9p62) and VitalDB Arrhythmia 1.0.0 labels (https://doi.org/10.13026/axd6-wm13) are publicly available under CC BY 4.0. Preserve the provider citations when reusing the derived case-level results.

The AF and non-AF extracts in MIMIC PERform Datasets v2.0 carry the Open Data Commons Open Database License v1.0. Their source license credits the MIMIC-III Waveform Database (https://doi.org/10.13026/c2607m) and Bashar's rhythm annotations (https://doi.org/10.6084/m9.figshare.12149091.v1). The latter annotations are under CC BY 4.0. The included provider notice is in analysis/provenance/MIMIC_PERform_source_LICENSE.txt. The original waveform archives are obtained from the provider.

The WESAD provider permits scientific, non-commercial use with credit to the owners. Its terms and download are at https://ubi29.informatik.uni-siegen.de/usi/data_wesad.html. The UCI record redirects licensing questions to that provider. This condition concerns the supplementary stress task.

For PPG-Sport, the source revision used here contains no explicit raw-recording redistribution license in its root listing or README. Obtain its recordings from https://github.com/LaserHu/PPG-Sport/tree/79e6f81448ddc2d038b784e0c02c08cf75ea2719. Users should resolve any further redistribution permission with the source provider.

PPG-DaLiA (https://doi.org/10.24432/C53890) and GalaxyPPG 1.0.0 (https://doi.org/10.5281/zenodo.14635823) list CC BY 4.0. Wearable Device 1.0.1 and SHDB-AF 1.0.1 carry ODC Attribution v1.0 in the acquired provider license files. The Stress-Predict repository supplies its own MIT notice. Consult each exact source release for the applicable data terms.
