"""Run two designed examples of the same equal-weighting error."""
import argparse
import json
from math import fsum
from signal_witness import check_equal_weight


def trial_power(trial):
    return fsum(x*x for x in trial) / len(trial)


def station_temperature(station):
    return station["celsius"]


def half_update(values):
    """Deliberate defect. This gives the newest record half the weight."""
    estimate = values[0]
    for value in values[1:]:
        estimate = (estimate + value) / 2
    return estimate


def incremental_mean(values):
    estimate = 0.0
    for count, value in enumerate(values, 1):
        estimate += (value - estimate) / count
    return estimate


# Expected answers are derived in README.md, independent of the functions above.
# The two zeros in the first fixture are separate trials with identical values.
EXAMPLES = {
    "trial power": (trial_power, [[0.0], [0.0], [3.0]], 3),
    "station temperature": (station_temperature, [
        {"id": "bay", "celsius": 10.0},
        {"id": "hill", "celsius": 13.0},
        {"id": "lake", "celsius": 19.0},
    ], 14),
}


def evaluate():
    for name, (measure, records, expected) in EXAMPLES.items():
        for algorithm in (half_update, incremental_mean):
            def analyze(rows):
                return algorithm([measure(row) for row in rows])
            yield {"example": name, "algorithm": algorithm.__name__,
                   "results": check_equal_weight(analyze, records, expected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="show every input and result")
    args = parser.parse_args()
    if args.json:
        print(json.dumps(list(evaluate()), indent=2, allow_nan=False))
        return
    for item in evaluate():
        rows = item["results"]
        outputs = sorted({r["observed"] for r in rows if "observed" in r})
        passed = sum(r["status"] == "pass" for r in rows)
        print(f"{item['example']} | {item['algorithm']} | expected {rows[0]['expected']:g}"
              f" | observed {outputs} | {passed}/6 orders passed")


if __name__ == "__main__":
    main()
