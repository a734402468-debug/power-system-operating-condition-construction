"""Reapply four allocation rules to stored transfer settings. Run with Python 3."""
import csv
from collections import Counter, defaultdict
from math import isclose
from pathlib import Path

DATA = Path(__file__).resolve().parent / "Allocations"
RULES = ("FF", "PF", "FP", "PP")
SIDES = ("sending", "receiving")
LIMIT = 2e-7


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(ok, label):
    if not ok:
        raise ValueError(f"Check failed for {label}")


def index(rows, *keys):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in keys) if len(keys) > 1 else row[keys[0]]
        check(key not in result, f"duplicate {key}")
        result[key] = row
    return result


def compare(value, stored, label):
    check(isclose(value, float(stored), rel_tol=1e-10, abs_tol=1e-14), label)


def read_setting(config, loads):
    """Use readbacks for factor ranges and requested inputs for J."""
    source = config["configuration"]
    fixed = set(config["fixed_loads"].split()) - {"none"}
    groups, ranges = {}, {}
    for side in SIDES:
        members = set(config[side + "_loads"].split())
        check(members == {i for i, x in loads.items() if x["side"] == side}, source)
        groups[side] = members - fixed
        factors = []
        for i in members:
            x = loads[i]
            check(x["adjustable"] == str(int(i not in fixed)), (source, i))
            factor = float(x["P_read_MW"]) / float(x["P0_MW"])
            compare(factor, x["factor_read"], (source, i, "factor_read"))
            if i not in fixed:
                factors.append(factor)
        ranges[side] = max(factors) - min(factors)
        compare(ranges[side], config["range_" + side], (source, side))
    check(set(loads) == fixed | groups["sending"] | groups["receiving"], source)
    j = sum((float(x["factor_set"]) - 1) ** 2 for x in loads.values())
    compare(j, config["J"], (source, "J"))
    return groups, ranges, j


def case14(settings, objectives):
    ratio = objectives["C14_PF"] / objectives["C14_FF"]
    check(round(100 * (ratio - 1), 2) == 5.91, "Case 14 change in J")
    print(f"Case 14  J(PF)/J(FF) = {ratio:.10f}  ({100 * (ratio - 1):+.2f}%)")
    for load, expected in (("L2", -22.079), ("L5", 22.079)):
        power, readback = [], []
        for source in ("C14_FF", "C14_PF"):
            x = settings[source][load]
            requested = float(x["P0_MW"]) * float(x["factor_set"])
            compare(requested, x["P_set_MW"], (source, load, "P_set_MW"))
            power.append(requested)
            readback.append(float(x["P_read_MW"]))
        shift = 1000 * (power[1] - power[0])
        check(round(shift, 3) == expected, ("Case 14 change in requested power", load))
        measured = 1000 * (readback[1] - readback[0])
        print(f"Case 14  PF minus FF at {load} = {shift:+.3f} kW (requested), "
              f"{measured:+.3f} kW (readback)")


def main():
    configs = index((r for r in read("Physical_configurations.csv")
                     if r["target_MW"] != "NA"), "configuration")
    raw = defaultdict(list)
    for x in read("Load_settings.csv"):
        if x["configuration"] in configs:
            raw[x["configuration"]].append(x)
    settings = {k: index(v, "load") for k, v in raw.items()}
    check(set(settings) == {k for k, r in configs.items() if r["local_result"] == "candidate"}
          and len(settings) == 26 and len(configs) == 28, "transfer records")
    cross = index(read("Cross_acceptance.csv"), "source_configuration", "tested_configuration")
    rows, objectives = [], {}
    for source, r in configs.items():
        if source not in settings:
            continue
        groups, ranges, objectives[source] = read_setting(r, settings[source])
        common = int(r["common_conditions_pass"])
        check(common in (0, 1), source)
        for rule in RULES:
            target = r["task"] + "_" + rule
            t = configs[target]
            for field in ("system", "task", "target_MW", "sending_loads", "receiving_loads",
                          "fixed_loads", "sum_tolerance_MW", "QP_tolerance_Mvar"):
                check(r[field] == t[field], (source, target, field))
            required = [s for s, code in zip(SIDES, rule) if code == "P"]
            recorded = [set(g.split()) for g in t["equal_factors"].split("|") if g != "none"]
            check(t["allocation"] == rule and recorded == [groups[s] for s in required], target)
            accepted = int(common and all(ranges[s] <= LIMIT for s in required))
            pair = (source, target)
            if source == target:
                kind = "own"
                check(accepted == int(r["AC_pass"]), pair)
            elif pair in cross:
                kind = "cross"
                x = cross[pair]
                check(required == [x["tested_side"]] and
                      set(x["tested_loads"].split()) == groups[required[0]], pair)
                for side in SIDES:
                    compare(ranges[side], x["range_" + side], (pair, side))
                compare(ranges[required[0]], x["tested_range"], pair)
                check(float(x["range_limit"]) == LIMIT and int(x["accepted"]) == accepted
                      and int(x["common_conditions_pass"]) == common, pair)
            else:
                kind = "additional"
            rows.append(dict(source_configuration=source, tested_configuration=target,
                             source_rule=r["allocation"], tested_rule=rule, comparison=kind,
                             range_sending=ranges["sending"], range_receiving=ranges["receiving"],
                             range_limit=LIMIT, common_conditions_pass=common, accepted=accepted))

    counts = Counter(x["comparison"] for x in rows)
    check(counts == {"own": 26, "cross": 24, "additional": 54} and len(cross) == 24,
          "comparison counts")
    check(len({s for s, _ in cross}) == 18, "sources in Cross_acceptance.csv")
    print("Passes by tested rule")
    print("Source  Settings   FF   PF   FP   PP")
    for source_rule in RULES:
        subset = [x for x in rows if x["source_rule"] == source_rule]
        passes = [sum(x["accepted"] for x in subset if x["tested_rule"] == r) for r in RULES]
        print(f"{source_rule:>6}{len(subset) // 4:10}" + "".join(f"{n:5}" for n in passes))
    for kind in ("own", "cross", "additional", "all"):
        subset = [x for x in rows if kind == "all" or x["comparison"] == kind]
        n = sum(x["accepted"] for x in subset)
        print(f"{kind:>10}  {n} accepted, {len(subset) - n} rejected")
    case14(settings, objectives)
    with (DATA / "Allocation_comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
