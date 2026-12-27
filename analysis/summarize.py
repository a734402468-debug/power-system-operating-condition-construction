"""Reproduce the counts from the accompanying tables without a simulator."""
from collections import Counter
import csv
import json
from math import isclose
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    with (root / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def positive(rows, field):
    return sum(r[field] == '1' for r in rows)


def triple(rows, field):
    c = Counter(r[field] for r in rows)
    return tuple(c[k] for k in ('1', '0', 'U'))


def by_id(rows, column):
    out = {r[column]: r for r in rows}
    assert len(out) == len(rows)
    return out


def spread(loads, group):
    factors = [float(loads[i]['factor_read']) for i in group.split()]
    return max(factors) - min(factors)


study = read('Study/Construction')
main = [r for r in study if int(r['case']) <= 12 and r['run'] == '1']
assert len({(r['case'], r['configuration']) for r in main}) == 48 == len(main)
print('Table 3    Correct specification, first completion, final completion')
for model in sorted({r['configuration'] for r in main}):
    rows = [r for r in main if r['configuration'] == model]
    print(model, *(positive(rows, f) for f in
          ('requirements_retained', 'first_completion', 'final_completion')))
direct = read('Study/Direct_solution')
print('Accepted first candidates from direct solution', positive(direct, 'AC_pass'), '/', len(direct))
errors = read('Study/Discrepancies')
assert {(r['case'], r['configuration']) for r in errors} == {
    (r['case'], r['configuration']) for r in main if r['requirements_retained'] == '0'}
unchanged = [r for r in errors if r['same_settings_as_direct'] == r['AC_pass'] == '1']
print('Discrepancies with unchanged verified settings', len(unchanged), '/', len(errors))
print('Table 7    Basic and linked formulations')
for form in ['basic', 'linked']:
    rows = [r for r in study if r['form'] == form]
    print(form, positive(rows, 'first_completion'), '/', len(rows))

# Recompute the objective, power totals, voltage margins and load-sharing tests.
configs = by_id(read('Allocations/Physical_configurations'), 'configuration')
loads = read('Allocations/Load_settings')
volts = read('Allocations/Bus_voltages')
candidates = {k for k, r in configs.items() if r['local_result'] == 'candidate'}
for data in [loads, volts]:
    assert {r['configuration'] for r in data} == candidates
print('Allocation study    AC sources', dict(Counter(r['AC_source'] for r in configs.values())))
for k in sorted(candidates):
    r = configs[k]
    x = by_id([a for a in loads if a['configuration'] == k], 'load')
    v = [a for a in volts if a['configuration'] == k]
    j = sum((float(a['factor_set']) - 1)**2 for a in x.values())
    assert isclose(j, float(r['J']), rel_tol=1e-8)
    delta = {i: float(a['P_read_MW']) - float(a['P0_MW']) for i, a in x.items()}
    for i, a in x.items():
        factor = float(a['P_read_MW']) / float(a['P0_MW'])
        assert isclose(factor, float(a['factor_read']), abs_tol=1e-12)
        assert .99-1e-7 <= factor <= 1.02+1e-7
        assert abs(float(a['Q_read_Mvar']) - factor*float(a['Q0_Mvar'])) <= float(r['QP_tolerance_Mvar'])
    tol = float(r['sum_tolerance_MW'])
    assert abs(sum(delta.values())) <= tol
    if r['target_MW'] != 'NA':
        for side, sign in [('sending_loads', -1), ('receiving_loads', 1)]:
            assigned = sum(delta[i] for i in r[side].split())
            assert abs(assigned - sign*float(r['target_MW'])) <= tol
    if r['equal_factors'] != 'none':
        assert all(spread(x, g) <= 2e-7 for g in r['equal_factors'].split('|'))
    for b in v:
        assert float(b['lower_pu']) <= float(b['AC_pu']) <= float(b['upper_pu'])
    if r['line_AC_pct'] != 'NA':
        loading = 100*max(float(r['line_I1_kA']), float(r['line_I2_kA']))/float(r['line_rating_kA'])
        assert isclose(loading, float(r['line_AC_pct']), abs_tol=1e-7)
        assert float(r['line_lower_pct']) <= float(r['line_AC_pct']) <= float(r['line_upper_pct'])
    assert r['AC_pass'] == '1'
for level in ['Lower', 'Higher']:
    rows = [r for r in configs.values() if r['task'] == level and r['allocation'] != 'free']
    print(level, 'target, accepted pairs', [r['allocation'] for r in rows if r['AC_pass'] == '1'])
cross = read('Allocations/Cross_acceptance')
for r in cross:
    x = by_id([a for a in loads if a['configuration'] == r['source_configuration']], 'load')
    accepted = spread(x, r['tested_loads']) <= float(r['range_limit']) and r['common_conditions_pass'] == '1'
    assert accepted == (r['accepted'] == '1')
print('Cross-acceptance', positive(cross, 'accepted'), '/', len(cross))
increase = float(configs['C14_PF']['J'])/float(configs['C14_FF']['J']) - 1
print(f'Table 8    Increase in J for Case 14    {100*increase:.2f}%')

requests = by_id(read('Formulations/Transfer_requests'), 'request_id')
responses = read('Formulations/Interface_responses')
pairs = read('Formulations/Transfer_pairs')
with (root/'Formulations/Messages.jsonl').open(encoding='utf-8') as f:
    messages = by_id([json.loads(line) for line in f], 'call_order')
assert len(messages) == len(responses) == 48
print('Table 9    Counts are ordered as correct, incorrect and unresolved')
for arm in 'STR':
    group = [r for r in responses if r['interface'] == arm]
    mapping = by_id(group, 'request_id')
    assert set(mapping) == set(requests)
    single = [r for r in group if r['variant'] in ('PF', 'FP')]
    stages = [r for r in group if r not in single]
    both = [r for r in pairs if r['interface'] == arm]
    for r in both:
        a, b = [mapping[r[s + '_request']]['core'] for s in ('PF', 'FP')]
        assert r['both_core'] == ('0' if '0' in (a, b) else '1' if a == b == '1' else 'U')
    for r in group:
        m = messages[int(r['call_order'])]
        assert (r['request_id'], arm) == (m['request_id'], m['interface'])
        if r['completion'] == '1':
            assert configs[r['AC_record']]['AC_pass'] == r['complete'] == '1'
    print(arm, 'pairs', triple(both, 'both_core'), 'single-side', triple(single, 'core'),
          'stage', positive(stages, 'C2_sharing'))
    print('  valid format, complete, verified', *(positive(group, f) for f in
          ('format_valid', 'complete', 'completion')))
    print('  complete after each parsing change', *(positive(group, f) for f in
          ('complete_D1', 'complete_D2')))
    print('  output tokens', sum(m['output_tokens'] for m in messages.values() if m['interface'] == arm))


def additional_checks():
    from pathlib import Path
    import csv, json
    from collections import Counter
    study=Path(__file__).resolve().parent/'Study'
    def read_case(file):
        with (study/(file+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    counts=read_case('Paired_tokens')
    assert len(counts)==10
    for form in ('basic','linked'):
        assert sorted(int(c['case']) for c in counts if c['form']==form)==[13,15,16,17,18]
    for key in ('output_tokens','total_tokens'):
        a,b=[sum(int(r[key]) for r in counts if r['form']==form) for form in ('basic','linked')]
        print('Matched tasks, '+key+f': {a} basic, {b} linked, reduction {100*(1-b/a):.2f}%')
    def key(r):return r['case'],r['configuration'],r['form'],r['run']
    construction={key(r):r for r in read_case('Construction')}
    ev=read_case('Response_evidence')
    rec=[json.loads(line) for line in (study/'Response_excerpts.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rec)==len(ev)==16
    assert {r['record_id'] for r in ev}=={r['record_id'] for r in rec}
    assert all((construction[key(r)]['requirements_retained']=='1')==(r['original_decision']=='certified') for r in ev)
    assert {(r['case'],r['configuration']) for r in ev if int(r['case'])<13}=={(r['case'],r['configuration']) for r in read_case('Discrepancies')}
    obs=read_case('Discrepancy_inputs')
    assert len(obs)==50
    print('Selected response records:',len(ev),'Load entries:',len(obs))

if __name__=='__main__':
    additional_checks()
