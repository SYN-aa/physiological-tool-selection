# Execution check

run_quick.py checks execution on a deterministic reduced subset. It is separate from the full experiments reported in the manuscript. For the complete task definitions, fitting settings, model outputs and statistical analysis, use README_P9.md and the root REPRODUCTION.md.

From this scientific package directory:

```text
python -B scripts/run_quick.py --data-root "<official-local-data-root>" --task af_afl --model classical --preset quick --output "<fresh-output-root>/execution_check"
```

Use a new output directory. Reduced execution-check outputs are not estimates of the manuscript's full-cohort performance. Participant roles remain fixed.
