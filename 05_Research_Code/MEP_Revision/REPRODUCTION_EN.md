# Reproduce the manuscript analyses

## Replay saved AF/AFL decisions and statistical tables

Use Python 3.13.9. From a fresh checkout of the repository, run:

```text
python -m pip install -r 05_Research_Code/MEP_Revision/requirements_revision.txt
python -m zipfile -e 03_Data/qualified_indices.zip 03_Data/qualified_indices
python -m zipfile -e reproduction/MEP_AF_Replay.zip .
python -m zipfile -e reproduction/MEP_Derived_Data.zip .
python -m zipfile -e reproduction/MEP_Fitted_Models.zip .
python -B -m pytest -q -p no:cacheprovider 05_Research_Code/MEP_Revision/test_mep_revision.py 02_Code/P10_statistical_analysis/test_statistical_core.py
python -B 05_Research_Code/MEP_Revision/mep_revision.py
python -B 05_Research_Code/MEP_Revision/final_diagnostics.py
python -B 05_Research_Code/MEP_Revision/reporting_diagnostics.py
python -B 05_Research_Code/MEP_Revision/summarize_operating_points.py --person-endpoints all_person_endpoints.csv --output table_replay
```

The replay uses the supplied AF probability cache and the fitted benefit policy. It writes 35 strategies to `06_Research_Results/Reproduction_Run`. Set `MEP_OUTPUT_DIR` to choose another output location. The diagnostics read saved records in `06_Research_Results/MEP_Revision`. The table script writes the AF/AFL rhythm-specific summaries, the paired rhythm-specific intervals and the SHDB-AF monitoring operating points. Paired AF/AFL intervals use 10000 draws with seed 20260921.

The two result archives contain the tables and derived signals used for this replay. The model archive supplies the original AF policy and the fitted checkpoints for the other manuscript experiments. Figure source tables and their current mapping are supplied under figures/.

## Rebuild waveform inputs and run full experiments

Acquire the data from the sources listed in [DATA_SOURCES.md](../../docs/DATA_SOURCES.md) and prepare the local layout described in [DATA_LAYOUT.md](../../docs/DATA_LAYOUT.md). For a VitalDB AF probability-cache rebuild, set `MEP_DATA_ROOT` to the prepared data root and `MEP_REBUILD_CACHE=1`. Point `MEP_OUTPUT_DIR` to a fresh location and run `mep_revision.py`. This reads the trusted AF checkpoints in the model archive and the prepared native-rate windows.

The [full reproduction guide](../../docs/REPRODUCTION.md) specifies the environment and commands for all task and model-family combinations. Full-run statistics consume the corresponding per-record and per-window results produced by those runs.
