"""Recount the first run for each common case and model in Common_tasks.csv.

first_model_correct is 1 for a faithful formulation, 0 for a confirmed error
and NA when the first response could not be assessed. All runs count in the
denominator. Acceptance requires a faithful formulation and AC verification.
final_ac_accepted includes first successes and successes after one revision.

error_replay describes a separate comparison of erroneous first formulations.
Only 'match' reproduces the reference inputs and its passing AC observation.
'different_inputs' has no matching AC observation, 'no_candidate' has no local
solution recorded and 'NA' denotes no replay. Replays never change acceptance.
"""

import csv
from collections import Counter
from pathlib import Path


TYPES = ("transfer", "voltage", "line_loading")
MODELS = ("M1", "M2", "M3", "M4")
REPLAYS = ("match", "different_inputs", "no_candidate")


def read_runs():
    with Path(__file__).with_name("Common_tasks.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    pairs = Counter((int(r["case"]), r["model"]) for r in rows)
    if pairs != Counter((c, m) for c in range(1, 13) for m in MODELS):
        raise ValueError("Expected one first run for every case and model")
    for r in rows:
        correct = r["first_model_correct"]
        first, final = r["first_ac_accepted"], r["final_ac_accepted"]
        allowed = REPLAYS if correct == "0" else ("NA",)
        if not (
            r["task_type"] == TYPES[(int(r["case"]) - 1) // 4]
            and correct in ("0", "1", "NA")
            and (first, final) in (("0", "0"), ("0", "1"), ("1", "1"))
            and (first == "0" or correct == "1")
            and r["error_replay"] in allowed
        ):
            raise ValueError(f"Invalid record for case {r['case']}, {r['model']}")
    return rows


def summarize(label, rows):
    status = Counter(r["first_model_correct"] for r in rows)
    first = sum(int(r["first_ac_accepted"]) for r in rows)
    final = sum(int(r["final_ac_accepted"]) for r in rows)
    matched = sum(r["error_replay"] == "match" for r in rows)
    print(f"{label:<14}{len(rows):>5}{status['1']:>9}{first:>10}{final:>10}"
          f"{status['0']:>8}{status['NA']:>10}{matched:>9}")


def main():
    runs = read_runs()
    print(f"{'Group':<14}{'Runs':>5}{'Correct':>9}{'First AC':>10}{'Final AC':>10}"
          f"{'Errors':>8}{'Unscored':>10}{'Matches':>9}")
    summarize("All", runs)
    for field, groups in (("task_type", TYPES), ("model", MODELS)):
        for group in groups:
            summarize(group, [r for r in runs if r[field] == group])

    replay = Counter(r["error_replay"] for r in runs if r["first_model_correct"] == "0")
    matches = [r for r in runs if r["error_replay"] == "match"]
    cases = Counter(int(r["case"]) for r in matches)
    print("Error replays", {k: replay[k] for k in REPLAYS})
    print("Matches by case", dict(sorted(cases.items())))
    print("Distinct cases with a match", len(cases))
    print("Voltage matches", sum(r["task_type"] == "voltage" for r in matches),
          "of", len(matches))


if __name__ == "__main__":
    main()
