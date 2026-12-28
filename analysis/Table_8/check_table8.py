"""Reproduce Table 8 and the breakdown of the seven T responses in Section 5.4."""
from pathlib import Path
import csv


def conjunction(statuses):
    values = set(statuses)
    assert values and values <= {"0", "1", "U"}
    if "0" in values:
        return "0"
    return "U" if "U" in values else "1"


def counts(values):
    return tuple(values.count(x) for x in ("1", "0", "U"))


if not __debug__:
    raise RuntimeError('Run without -O so all checks are active.')

source = Path(__file__).resolve().parents[1] / 'Formulations' / 'Interface_responses.csv'
with source.open(newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))
assert sorted(int(r["call_order"]) for r in rows) == list(range(1, 49))
core_fields = ["base", "precision", "adjustable", "C1_transfer", "C2_sharing"]
extra_fields = ["C3_total", "C4_PQ", "C5_bounds_fixed", "C6_voltage", "C7_retained"]
cases = [1, 2, 3, 4, 13, 14, 15]
targets = {f"C{i:02}_{side}" for i in cases for side in ["PF", "FP"]}
states = {"C03_PP_final", "C03_PP_accepted"}
eligible = (targets | states) - {"C04_PF"}
relaxed = {}
complete = {}
core_pass = {}
print("Form | pairs (1,0,U) | individual (1,0,U) | JSON format full relaxed AC | AC records")
for form in "STR":
    by_id = {r["request_id"]: r for r in rows if r["interface"] == form}
    assert set(by_id) == targets | states
    assert {k for k,r in by_id.items() if r["reference_candidate"] == "1"} == eligible
    for k,r in by_id.items():
        assert r["core"] == conjunction(r[field] for field in core_fields)
        required = ["format_valid","core"] + extra_fields
        assert (r["complete"] == "1") == all(r[f] == "1" for f in required)
        if k not in eligible:
            assert r["completion"] == "NA"
        else:
            assert (r["completion"] == "1") == (r["complete"] == "1" and r["AC_record"] != "NA")
    individual = [by_id[k]["core"] for k in targets]
    pairs = [conjunction(by_id[f"C{i:02}_{side}"]["core"] for side in ("PF","FP")) for i in cases]
    core_pass[form] = {k for k in targets if by_id[k]["core"] == "1"}
    relaxed[form] = {k for k,r in by_id.items() if r["complete_D2"] == "1"}
    complete[form] = {k for k in eligible if by_id[k]["completion"] == "1"}
    for k in complete[form] & states:
        expected = "admissible" if k.endswith("final") else "excluded"
        assert by_id[k]["test_state_outcome"] == expected
    n_ac = len({by_id[k]["AC_record"] for k in complete[form]})
    lower = [sum(int(r[field]) for r in by_id.values()) for field in
             ("json_readable", "format_valid", "complete", "complete_D2")]
    print(form, counts(pairs), counts(individual), lower + [len(complete[form])], n_ac, sep=" | ")
    if form == "T":
        unit = {k for k in targets & relaxed[form] if by_id[k]["core"] == "U"}
        assert all(by_id[k]["amount_type"] == "explicit_MW" for k in unit)
        assert relaxed[form] == core_pass[form] | unit | states
        print("  T, relaxed format:", sorted(core_pass[form]), "+", sorted(unit), "+", sorted(states))
assert core_pass["R"] <= core_pass["S"] and complete["R"] <= relaxed["S"]
