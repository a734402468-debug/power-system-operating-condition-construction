"""Case 5 voltage response and Case 14 adjustment limits (standard library)."""
import argparse
import csv
from math import fsum
from pathlib import Path
import sys

FOLDER = Path(__file__).resolve().parent
STATES = ('Original', 'Light load', 'Heavy load', 'Load redistribution',
          'Generation redispatch')
INCREASES = (10.51133945811713, 11.099548646622157)
BANDS = ((-5000, 5000), (1000, 1500), (-2000, 2000)) + ((-5000, 5000),) * 3
P_TOL = 1.3636184692382813e-5
Q_TOL = 3.3364502601314728e-6
SPREAD = 2e-7


def read(name, keys, nrows):
    """Index by study conditions and reject duplicate or missing rows."""
    data = {}
    with (FOLDER / name).open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            for col in ('increase_MW', 'tolerance_kVA'):
                if col in row:
                    row[col] = float(row[col])
            key = tuple(row[k] for k in keys)
            assert key not in data, (name, key)
            data[key] = row
    assert len(data) == nrows, name
    return data


def inputs():
    loads = read('case5_q_loads.csv', ('reference', 'increase_MW', 'allocation'), 34)
    ac = read('case5_q_ac.csv', ('reference', 'q_limits', 'tolerance_kVA',
                                 'increase_MW', 'allocation'), 150)
    return loads, ac


def voltages(row):
    assert row['status'] == 'observed'
    return [float(row[f'U{i}_pu']) for i in range(1, 7)]


def drop(ref, trial):
    return [(v - u) * 1e6 for v, u in zip(voltages(ref), voltages(trial))]


def margin(drops):
    return min(min(d - lo, hi - d) for d, (lo, hi) in zip(drops, BANDS))


def slack_ok(row):
    return (0 <= float(row['slack_P_MW']) <= 1000 and
            -67 <= float(row['slack_Q_Mvar']) <= 200)


def loads_pq(row):
    return tuple([float(row[f'L{i}_{col}']) for i in range(1, 7)]
                 for col in ('P_MW', 'Q_Mvar'))


def changes(base, trial, bounds, fixed):
    p, q = loads_pq(base)
    x, y = loads_pq(trial)
    dp = [a - b for a, b in zip(x, p)]
    dq = [a - b for a, b in zip(y, q)]
    scale = [a / b for a, b in zip(x, p)]
    assert all(bounds[0] - 1e-7 <= a <= bounds[1] + 1e-7 for a in scale)
    assert all(abs(q0 * f - q1) <= Q_TOL for q0, f, q1 in zip(q, scale, y))
    assert all(dp[i-1] == dq[i-1] == 0 for i in fixed)
    return dp, dq, scale


def slopes(ac, state, limits, p):
    """Local positive-drop sensitivities per MW at a fixed Q/P for each load."""
    base = ac[state, limits, 1, 0, 'Base']
    steps = [drop(base, ac[state, limits, 1, 0, 'Step L' + k]) for k in '124']
    return [((a + b) / (0.005 * (p[0] + p[1])), c / (0.005 * p[3]))
            for a, b, c in zip(*steps)]


def interval(h, p, slopes_by_bus):
    """Intersect the device bounds with all six voltage bands in x = delta P4."""
    lo, hi = max(0, h - 0.2 * (p[0] + p[1])), min(h, 0.2 * p[3])
    for (a, b), (left, right) in zip(slopes_by_bus, BANDS):
        # The local drop is a*(h-x) + b*x.
        if a == b:
            if not left <= a*h <= right:
                return None, None
            continue
        x1, x2 = sorted(((left-a*h)/(b-a), (right-a*h)/(b-a)))
        lo, hi = max(lo, x1), min(hi, x2)
    return (lo, hi) if lo <= hi else (None, None)


def summarize():
    """Return one row per planned comparison, keeping uncomputed trials empty."""
    loads, ac = inputs()
    results = []
    for state in STATES:
        base = loads[state, 0, 'Base']
        p, _ = loads_pq(base)
        fixed = ac[state, 'off', 1, 0, 'Base']
        for mode in ('off', 'on'):
            sens = slopes(ac, state, mode, p)
            arms = ('Separate', 'Common') + (('Reallocated',) if mode == 'on' else ())
            for tol in (1, 0.01):
                ref = ac[state, mode, tol, 0, 'Base']
                for h in INCREASES:
                    low, high = interval(h, p, sens)
                    for arm in arms:
                        trial = ac[state, mode, tol, h, arm]
                        rec = dict(reference=state, q_limits=mode, tolerance_kVA=tol,
                                   increase_MW=h, allocation=arm, status='empty',
                                   L4_low_MW=low, L4_high_MW=high, L4_set_change_MW=None,
                                   L4_change_MW=None, change_P_MW=None, change_Q_Mvar=None,
                                   predicted_drop_micro_pu=None, AC_drop_micro_pu=None,
                                   AC_margin_micro_pu=None, fixed_margin_micro_pu=None)
                        results.append(rec)
                        if arm == 'Reallocated' and low is None:
                            assert trial['status'] == 'empty'
                            assert (state, h, arm) not in loads and trial['U2_pu'] == ''
                            continue
                        demand = loads[state, h, arm]
                        dp, dq, scale = changes(base, demand, (1, 1.2), (3, 5, 6))
                        assert abs(fsum(dp) - h) <= P_TOL
                        linked = scale[:2] + ([scale[3]] if arm == 'Common' else [])
                        assert max(linked) - min(linked) <= SPREAD
                        x = float(demand['L4_set_change_MW'])
                        if arm == 'Common':
                            assert abs(x - h*p[3]/(p[0]+p[1]+p[3])) < 1e-9
                        if arm == 'Reallocated' or (arm == 'Separate' and mode == 'off'):
                            assert abs(x - (low+high)/2) < 1e-9
                        for i, d in enumerate(dp):
                            target = (h-x)*p[i]/(p[0]+p[1]) if i < 2 else x if i == 3 else 0
                            assert abs(d-target) <= 1e-7*p[i]
                        a, b = sens[1]
                        measured = drop(ref, trial)
                        score = margin(measured)
                        rec.update(status='pass' if score >= 0 and slack_ok(trial) else 'fail',
                                   L4_set_change_MW=x, L4_change_MW=dp[3],
                                   change_P_MW=fsum(dp), change_Q_Mvar=fsum(dq),
                                   predicted_drop_micro_pu=a*(h-x)+b*x,
                                   AC_drop_micro_pu=measured[1], AC_margin_micro_pu=score,
                                   fixed_margin_micro_pu=margin(drop(fixed, trial)))
    return results


def capacity():
    """Reconstruct the Case 14 screen, including the cap added after formulation."""
    loads, ac = inputs()
    case14 = read('case14_q_limits.csv', ('tolerance_kVA', 'allocation'), 4)
    base = loads['Original', 0, 'Base']
    p, _ = loads_pq(base)
    totals = []
    for tol in (1, 0.01):
        v0 = voltages(ac['Original', 'on', tol, 0, 'Base'])
        for rule in ('FF', 'PF'):
            row = case14[tol, rule]
            assert row['q_limits'] == 'on' and row['reference'] == 'Original'
            dp, dq, scale = changes(base, row, (0.99, 1.02), (3,))
            assert abs(fsum(dp)) <= P_TOL
            assert abs(dp[1] + dp[4] + 0.2) <= P_TOL
            assert abs(dp[0] + dp[3] + dp[5] - 0.2) <= P_TOL
            assert max(abs(u-float(row[f'U{i}_pu'])) for i, u in enumerate(v0, 1)) <= 0.005
            assert slack_ok(row) and row['original_task'] == 'pass'
            lower = 1000*(0.2-P_TOL)/2
            if rule == 'PF':
                assert abs(scale[1]-scale[4]) <= SPREAD
                lower = 1000*p[4]/(p[1]+p[4]) * (0.2-P_TOL-p[1]*SPREAD)
            peak = 1000*max(map(abs, dp))
            assert abs(peak-float(row['peak_kW'])) < 1e-8
            assert abs(lower-float(row['sending_lower_kW'])) < 1e-8
            assert lower <= peak
            assert ((peak <= 110 and row['cap_110_kW'] == 'witness') or
                    (lower > 110 and row['cap_110_kW'] == 'excluded'))
            totals.append((tol, rule, peak, lower, row['cap_110_kW']))
        assert totals[-1][3]-totals[-2][2] >= 25
    return totals


def check(rows):
    index = {(r['reference'], r['q_limits'], r['increase_MW'], r['allocation'],
              r['tolerance_kVA']): r for r in rows}
    assert len(index) == len(rows) == 100
    # Link the two matched increases to the original five-point voltage sweep.
    source = FOLDER / 'voltage_response.csv'
    if source.exists():
        matched = 0
        with source.open(encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                h = float(r['increase_MW'])
                if r['case'] == '5' and h in INCREASES:
                    observed = index[r['reference'], 'off', h, r['growth_rates'], 1]
                    for col in ('AC_margin_micro_pu', 'AC_drop_micro_pu',
                                'predicted_drop_micro_pu', 'change_P_MW', 'change_Q_Mvar'):
                        assert abs(float(r[col])-observed[col]) < 5.01e-7
                    matched += 1
        assert matched == 20
    # The strict reference-generator bound changes one classification.
    flips = []
    for key, r in index.items():
        if key[-1] != 1:
            continue
        t = index[(*key[:-1], 0.01)]
        if r['status'] != t['status']:
            flips.append(key[:-1])
        if r['status'] == 'empty':
            assert key[:-1] == ('Heavy load', 'on', INCREASES[1], 'Reallocated')
            continue
        for field in ('AC_margin_micro_pu', 'fixed_margin_micro_pu'):
            assert (r[field] >= 0) == (t[field] >= 0)
    assert flips == [('Light load', 'on', INCREASES[1], 'Separate')]
    for tol in (1, 0.01):
        for arm, expected in [('Separate', 3), ('Common', 0), ('Reallocated', 5)]:
            group = [index[s, 'on', INCREASES[0], arm, tol] for s in STATES]
            assert sum(r['status']=='pass' for r in group) == expected
            if arm == 'Reallocated':
                assert sum(r['fixed_margin_micro_pu'] >= 0 for r in group) == 2
        group = [index[s, 'on', INCREASES[1], 'Reallocated', tol] for s in STATES]
        assert [r['status'] for r in group] == ['pass','pass','empty','fail','pass']


def report(rows, caps):
    print('Case 5. Counts by Q setting, nodal tolerance (kVA), increase (MW), allocation')
    print('Columns: task passes / trials, voltage passes, fixed-band voltage passes, untested')
    for mode in ('off','on'):
        for tol in (1,0.01):
            for h in INCREASES:
                for arm in ('Separate','Common','Reallocated'):
                    v = [r for r in rows if (r['q_limits'], r['tolerance_kVA'], r['increase_MW'],
                         r['allocation']) == (mode,tol,h,arm) and r['status']!='empty']
                    if v:
                        print(f"{mode:3} {tol:4} {h:9.6f} {arm:11}",
                              str(sum(r['status']=='pass' for r in v))+'/'+str(len(v)),
                              sum(r['AC_margin_micro_pu'] >= 0 for r in v),
                              sum(r['fixed_margin_micro_pu'] >= 0 for r in v), 5-len(v))
    base, ac = inputs()
    monitored = [float(ac['Heavy load', mode, 1, 0, 'Base']['monitored_Q_Mvar'])
                 for mode in ('off', 'on')]
    print('Heavy load, monitored generator Q at the reference (Mvar), limits off and on:',
          *(round(x, 3) for x in monitored))
    p, _ = loads_pq(base['Heavy load', 0, 'Base'])
    a, b = slopes(ac, 'Heavy load', 'on', p)[1]
    sub = {r['allocation']: r for r in rows if r['reference']=='Heavy load' and
           r['q_limits']=='on' and r['increase_MW']==INCREASES[0] and r['tolerance_kVA']==1}
    def difference(field):
        return sub['Separate'][field] - sub['Reallocated'][field]
    print('Heavy load, 10.511 MW. Bus 101 voltage-drop sensitivities (micro p.u./MW):',
          round(a,6), round(b,6))
    print('L4 additional share (MW):', round(-difference('L4_set_change_MW'),6))
    print('Reduction in drop (micro p.u.), predicted and observed:',
          round(difference('predicted_drop_micro_pu'),3), round(difference('AC_drop_micro_pu'),3))
    print('One strict generator check changed at light load, 11.100 MW, Separate.')
    print('Slack Q (Mvar) at 1 and 0.01 kVA:',
          *(ac['Light load','on',tol,INCREASES[1],'Separate']['slack_Q_Mvar'] for tol in (1,0.01)))
    print('All voltage decisions were unchanged at the two nodal tolerances.')
    print('Case 14. Tolerance (kVA), allocation, peak and sending bound (kW), cap result')
    for tol, rule, peak, lower, result in caps:
        print(tol, rule, round(peak,6), round(lower,6), result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', action='store_true', help='write the Case 5 results to stdout')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run without -O so all checks are active.')
    summary = summarize()
    check(summary)
    bounds = capacity()
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(summary[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(summary)
    else:
        report(summary, bounds)
