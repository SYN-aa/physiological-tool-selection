# Full research reproduction

The scientific protocol is PM_P6_20261010_v1 with seed 20260921. The result identifiers P9_full_20261011_v1 and P10_statistics_20261011_v1 identify the full-model outputs and statistical evidence used in the manuscript.

The source tree preserves sibling 02_Code, 03_Data and 04_Results directories. Participant assignments are fixed by source; all records and wrists of a person share their role. Source acquisition references and qualified data schemas are in DATA_SOURCES.md and the package guides.

## Full-model computation

Use the recorded Windows 11 CPU environment: Python 3.12.4, PyTorch 2.14.0+cpu and the supplied dependency pins. Four PyTorch/BLAS threads were used for profiling. From 02_Code/physiological_tool_selection:

```text
python -B scripts/run_full.py --data-root "<official-local-data-root>" --task af_afl --model classical --preset full --output "<fresh-output-root>/af_afl_classical_full"
```

Tasks are af_afl, hr_reliability, stress and continuous_monitoring, each with classical and cnn. Execute serially into distinct fresh directories. Monitoring uses separately fitted 10 and 30 s contexts. The fixed allocations, eligible windows, fit settings and source definitions must match the manuscript.

## Statistical analysis

From 02_Code/P10_statistical_analysis, run run_statistics.py, run_diagnostics.py, run_sensitivity.py, run_interpretation.py, run_monitor_constraints.py and make_manifest.py with the reproduced full-result root and a fresh analysis directory. Exact arguments and scratch-cache requirements are in its README.md. The output tables define participant-cluster intervals, source-specific endpoints and the five prespecified classical contrasts.

The full research tree retains models, predictions, exposure/event records and manifest hashes. The compact submission archives include the inputs needed for the supplied fixed-model AF analysis; full source-waveform reproduction requires the legally acquired original datasets and qualified intermediates.

## Scientific interpretation

Primary comparisons aggregate within participant, then across participants. Preserve paired wrists, source strata, no-report cases and missing conditional risks. Retrospective trigger/component comparisons have exploratory status. The HR reference-replacement path is an offline information upper bound. Monitoring delay, detection, false alarms, reporting and exposure use distinct denominators. CPU timing excludes physical collection and communication.

The repository README describes the bundled data for the saved-result analyses and the inputs for full waveform runs.
