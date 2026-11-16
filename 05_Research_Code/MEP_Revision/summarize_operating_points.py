"""Derive the AF rhythm and monitoring table values from saved decisions."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from local_paths import ROOT


STRATEGIES = {
    "benefit": "original_adaptive",
    "quality": "original_quality",
    "uncertainty": "uncertainty_matched",
}
RHYTHMS = {0: "N", 1: "AF/AFL"}
REPORTING = ["correct", "wrong", "withheld", "calls"]
MONITOR_METRICS = [
    "miss_penalized_delay", "detection_rate", "FAR_per_non_target_hour",
    "report_fraction", "negative_alarm_occupancy", "heavy_calls_per_valid_hour",
    "normalized_cost_per_valid_hour",
]
SEED = 20260921
REPLICATES = 10000


def rhythm_outputs(predictions):
    selected = predictions.loc[predictions.strategy.isin(STRATEGIES.values())].copy()
    selected["wrong"] = selected["report"] & selected["wrong"]
    selected["correct"] = selected["report"] & ~selected["wrong"]
    selected["withheld"] = ~selected["report"]
    people = selected.groupby(["strategy", "label", "subject"], sort=True)[REPORTING].mean()
    points, paired = [], []
    for label, rhythm in RHYTHMS.items():
        series = {short: people.loc[key, label] for short, key in STRATEGIES.items()}
        reference = series["benefit"]
        assert all(len(values) == 30 and values.index.equals(reference.index) for values in series.values())
        for short, values in series.items():
            points.append({"strategy": short, "rhythm": rhythm, "people": len(values), **values.mean().to_dict()})
        for metric in REPORTING:
            for comparator in ("quality", "uncertainty"):
                delta = (reference[metric] - series[comparator][metric]).to_numpy()
                rng = np.random.default_rng(SEED)
                means = delta[rng.integers(len(delta), size=(REPLICATES, len(delta)))].mean(axis=1)
                lower, upper = np.quantile(means, [.025, .975], method="linear")
                paired.append({
                    "left": "benefit", "right": comparator, "rhythm": rhythm, "metric": metric,
                    "estimate": delta.mean(), "CI95_low": lower, "CI95_high": upper,
                    "independent_people": len(delta), "contributing_people": len(delta),
                    "valid_replicates": REPLICATES, "requested_replicates": REPLICATES,
                    "seed": SEED, "undefined_reason": None,
                })
    return pd.DataFrame(points), pd.DataFrame(paired)


def monitor_outputs(endpoints):
    summaries = []
    for model in ("classical", "cnn"):
        for schedule in ("fixed", "adaptive"):
            people = endpoints.loc[endpoints.source.eq("SHDB-AF") &
                                   endpoints.model.eq(model) & endpoints.strategy.eq(schedule)]
            assert people.subject.nunique() == len(people) == 30
            assert int(people.events.sum()) == 167
            summary = {
                "model": model, "schedule": schedule, "people": len(people),
                "detected_onsets": int(people.detected.sum()), "qualifying_onsets": int(people.events.sum()),
                "withheld_time_fraction": (people.no_decision_seconds / (3600 * people.valid_signal_hours)).mean(),
                **people[MONITOR_METRICS].mean().to_dict(),
            }
            if schedule == "fixed":
                summary["heavy_only_repricing_per_valid_hour"] = 9 * summary["heavy_calls_per_valid_hour"]
            summaries.append(summary)
    return pd.DataFrame(summaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path,
                        default=ROOT / "06_Research_Results/MEP_Revision/strategy_predictions.csv.gz")
    parser.add_argument("--person-endpoints", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    points, intervals = rhythm_outputs(pd.read_csv(args.predictions))
    monitoring = monitor_outputs(pd.read_csv(args.person_endpoints))
    args.output.mkdir(parents=True, exist_ok=True)
    points.to_csv(args.output / "AF_Rhythm_Operating_Points.csv", index=False)
    intervals.to_csv(args.output / "AF_Rhythm_Paired_Intervals.csv", index=False)
    monitoring.to_csv(args.output / "Monitor_Operating_Points.csv", index=False)


if __name__ == "__main__":
    main()
