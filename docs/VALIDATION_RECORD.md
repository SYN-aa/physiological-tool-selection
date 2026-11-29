# Supporting package validation

This package retains the scientific code, frozen inputs and derived results of baseline v1.1.0 and Supplementary Analysis v1.2. Documentation and figure-input locations were updated for the supporting-only public layout.

- Original baseline files were checked by Git blob SHA-1 against public commit 155791c7e4ff12ab8d143500ff3fe2601e5a6c12 before updating documentation.
- The consolidated research code passed 21 existing replay/statistical tests. The 35-strategy replay completed and the scientific output verifier passed.
- All twelve additional result CSVs matched recomputation with absolute tolerance 1e-10 and relative tolerance 1e-9. Both MIMIC tables were replayed from 19 AF and 16 non-AF provider recordings.
- Numerical checks used Python 3.13.9, NumPy 2.3.5, pandas 2.3.3, SciPy 1.16.3, joblib 1.5.2 and, for waveform replay, wfdb 4.3.1.
- Code and frozen numerical data were compared byte-for-byte with the previously verified consolidated package when preparing this supporting-only layout.
- Twelve baseline figure source-data CSVs and the Figure 3 input tables are included. The figure map covers seven main and twelve supplementary figures.
- Package checks verify archive integrity, source-data mappings, citation metadata, file inventory and upload size limits.

The original full waveform-based training and hardware timing pipelines are supplied with their recorded environment and source-data requirements. The validation above concerns frozen-model replay. The manifest identifies the exact package files.
