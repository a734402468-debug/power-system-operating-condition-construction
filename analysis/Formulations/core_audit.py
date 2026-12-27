"""Reproduce the core comparison and run post hoc sensitivity checks."""
import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent,
                    help="directory containing the four input files")
parser.add_argument("--details", action="store_true", help="print per-response CSV")
args = parser.parse_args()
forms = "STR"
# M accepts explicit MW. E treats free as adding no equality alongside same.
# F excludes explicitly fixed, non-variable members of a free allocation.
policies = ("original", "M", "E", "F", "ME", "MF", "EF", "MEF")
fields = ("base", "precision", "adjustable", "C1_transfer", "C2_sharing", "core")


def read(name):
    with (args.data / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(ok, context):
    if not ok:
        raise ValueError(f"Data or reconstruction mismatch at {context}")


def flag(ok):
    return "1" if ok else "0"


def joint(values):
    return "0" if "0" in values else "U" if "U" in values else "1"


def amount(d, groups, loads):
    if isinstance(d, (int, float)):
        return "number", d
    if d[0] == "ratio":
        members = groups(d[2])
        return "ratio", d[1] * sum(loads[i][0] for i in sorted(members))
    if d[1] == "kW":
        return "kW", d[0] / 1000
    check(d[1] == "MW", d)
    return "explicit_MW", d[0]


def sharing(rows, expected, fixed, policy):
    if any(mode not in ("free", "same") for _, mode, _ in rows):
        return "U"
    actual = [(g - fixed if "F" in policy and mode == "free" else g,
               mode, stage if mode == "same" else None) for g, mode, stage in rows]
    if "E" in policy:
        tied = {g for g, mode, _ in actual if mode == "same"}
        actual = [r for r in actual if r[1] != "free" or r[0] not in tied]
    return flag(Counter(actual) == Counter(expected))


def assess(r, key, card):
    out = dict(request_id=r["request_id"], interface=r["interface"], target_MW=key["target_MW"])
    try:
        u = json.loads(r["response_text"].replace("\\n", "\n"))
    except json.JSONDecodeError:
        out.update(json_readable="0", direction_groups_stage="U", amount_type="unreadable",
                   interpreted_MW="NA", MW_if_M="NA", amount_if_M="U", C2_E="U", C2_F="U")
        out.update(dict.fromkeys(fields + policies, "U"))
        return out

    variables = frozenset(u["vars"])
    allowed = frozenset(card["authorized_writes"])
    loads = card["loads_P0_MW_Q0_Mvar"]
    sets = {k: frozenset(v) for k, v in card["declared_sets"].items()}
    sets.update({k.lower(): v & variables for k, v in sets.items()})
    sets.update(L=frozenset(loads), U=variables, Z=frozenset(loads) - variables)

    def group(g):
        if isinstance(g, str):
            return sets[g]
        check(len(set(g)) == len(g) > 0, g)
        return frozenset(g)

    out.update(json_readable="1", base=flag(u["base"] == card["base"]),
               precision=flag(u["precision"] == "card"),
               adjustable=flag(variables == allowed and len(variables) == len(u["vars"])))
    sides = ("sending", "receiving")
    source, sink = [frozenset(key[s + "_loads"].split()) for s in sides]
    z = u["transfer"]
    if r["interface"] == "S":
        signed = [(group(g), qty, at) for g, qty, at in z]
    else:
        signed = [(group(z["from"]), "-" + z["qty"], z["at"]),
                  (group(z["to"]), "+" + z["qty"], z["at"])]
    target = [(source, "-d", "final"), (sink, "+d", "final")]
    direction = flag(Counter(signed) == Counter(target))
    kind, mw = amount(u["d"], group, loads)
    goal = float(key["target_MW"])
    correct = flag(abs(mw - goal) <= 2 * math.ulp(goal))
    explicit = kind == "explicit_MW"
    out.update(direction_groups_stage=direction, amount_type=kind, MW_if_M=mw, amount_if_M=correct,
               interpreted_MW="NA" if explicit else str(mw),
               C1_transfer=joint([direction, "U" if explicit else correct]))

    allocation = u["allocation"]
    if r["interface"] == "R":
        rows = [(group(z[role]) & variables, *allocation[role]) for role in ("from", "to")]
    else:
        rows = [(group(g), mode, stage) for g, mode, stage in allocation]
    fixed = frozenset().union(*(group(g) for g, what, stage in u["fixed"]
                                if what == "PQ" and stage == "both")) - variables
    expected = []
    for side, members in zip(sides, (source, sink)):
        mode = key[side + "_rule"]
        expected.append((members & allowed, mode, key["sharing_stage"] if mode == "same" else None))
    for policy in policies:
        c1 = joint([direction, correct]) if "M" in policy else out["C1_transfer"]
        c2 = sharing(rows, expected, fixed, policy)
        if policy == "original":
            out["C2_sharing"] = c2
        if policy in ("E", "F"):
            out["C2_" + policy] = c2
        out[policy] = joint([out["base"], out["precision"], out["adjustable"], c1, c2])
    out["core"] = out["original"]
    return out


requests = {r["request_id"]: r for r in read("Transfer_requests.csv")}
responses = read("Interface_responses.csv")
with (args.data / "Messages.jsonl").open(encoding="utf-8") as stream:
    calls = {m["call_order"]: m for m in map(json.loads, stream)}
check(len(requests) == 16 and len(responses) == len(calls) == 48, "input sizes")
cards, results = {}, {}
for r in responses:
    k, f = r["request_id"], r["interface"]
    key = requests[k]
    msg = calls[int(r["call_order"])]
    check((k, f) == (msg["request_id"], msg["interface"]) and (k, f) not in results, (k, f))
    card = json.loads(msg["messages"][-1]["content"].splitlines()[-1])
    check(cards.setdefault(k, card) == card, k)
    check(card["loads_P0_MW_Q0_Mvar"] == json.loads(key["base_loads_MW_Mvar"]), k)
    check(set(card["authorized_writes"]) == set(key["adjustable_loads"].split()), k)
    for side in ("sending", "receiving"):
        check(set(card["declared_sets"][key[side + "_group"]]) == set(key[side + "_loads"].split()), k)
    x = results[k, f] = assess(r, key, card)
    for name in fields + ("json_readable", "amount_type", "interpreted_MW"):
        check(x[name] == r[name], (k, f, name))

variants = {(r["case"], r["variant"]): k for k, r in requests.items() if r["variant"] in ("PF", "FP")}
cases = sorted({case for case, _ in variants}, key=int)
stages = [k for k, r in requests.items() if r["variant"].startswith("PP_")]
check((len(variants), len(cases), len(stages)) == (14, 7, 2), "design")
pairs = read("Transfer_pairs.csv")
check(len(pairs) == 21 and {(r["case"], r["interface"]) for r in pairs} == {(c, f) for c in cases for f in forms}, "pairs")
for p in pairs:
    c, f = p["case"], p["interface"]
    for v in ("PF", "FP"):
        check(p[v + "_request"] == variants[c, v], (c, f, v))
        check(p[v + "_core"] == results[variants[c, v], f]["core"], (c, f, v))
    for col, field in (("both_core", "core"), ("both_transfer", "C1_transfer"), ("both_sharing", "C2_sharing")):
        check(p[col] == joint([results[variants[c, v], f][field] for v in ("PF", "FP")]), (c, f, col))


def triple(values):
    return "/".join(str(values.count(s)) for s in "10U")


if args.details:
    columns = ("request_id", "interface", "json_readable", "target_MW", "direction_groups_stage",
               "amount_type", "interpreted_MW", "MW_if_M", "amount_if_M", *fields, "C2_E", "C2_F",
               *policies[1:])
    writer = csv.DictWriter(sys.stdout, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(results.values())
else:
    print("All 48 responses and 21 pair records agree with the archived core fields.")
    print("Counts per form across 16 requests. Only readable JSON enters the field checks.")
    print("Form   Readable   Direction/groups/stage correct   Explicit MW   Wrong amount   PP sharing")
    for f in forms:
        readable = [results[k, f] for k in requests if results[k, f]["json_readable"] == "1"]
        directions = sum(x["direction_groups_stage"] == "1" for x in readable)
        explicit = sum(x["amount_type"] == "explicit_MW" for x in readable)
        wrong = [x for x in readable if x["amount_if_M"] == "0"]
        check(all(x["amount_type"] == "ratio" for x in wrong), f)
        stage = triple([results[k, f]["C2_sharing"] for k in stages])
        print(f"{f:7}{len(readable):<11}{directions:<33}{explicit:<14}{len(wrong):<15}{stage}")
    print()
    print("Policy   Form  PF + FP (14)  Pairs (7)  Passing cases   [correct/incorrect/unresolved]")
    for policy in policies:
        for f in forms:
            scores = {c: [results[variants[c, v], f][policy] for v in ("PF", "FP")] for c in cases}
            both = {c: joint(v) for c, v in scores.items()}
            passed = ", ".join(c for c in cases if both[c] == "1") or "-"
            print(f"{policy:9} {f:4}  {triple(sum(scores.values(), [])):11}  {triple(list(both.values())):9}  {passed}")
