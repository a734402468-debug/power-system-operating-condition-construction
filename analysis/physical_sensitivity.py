"""Reproduce the allocation and Bus 1 sensitivity comparisons offline.

Run python physical_sensitivity.py in the analysis directory (Python 3.8+).
All AC values come from the supplied observations. No power flow is run.
The local extrema are those computed by Figure_5/allocation_voltage.py.
"""
from pathlib import Path
from math import inf, isclose
import csv
import json

root = Path(__file__).resolve().parent


def read(name):
    with (root / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(name, columns, rows):
    with (root / 'Allocations' / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


data = json.loads((root / 'Figure_5/regional_inputs.json').read_text(encoding='utf-8'))
slope = dict(zip(data['load_order'], data['responses']['B1_pu']['coefficients']))
configs = {r['configuration']: r for r in read('Allocations/Physical_configurations')}
loads = {(r['configuration'], r['load']): r for r in read('Allocations/Load_settings')}
band = 20.0  # half-width in millionths of a p.u., as in Fig. 5

# Minimum sum of squared factor changes at exact signed group totals.
# Use the free variant for reference inputs, including for rules with no solution.
splits, gaps = [], []
for k, c in configs.items():
    if not c['task'].startswith('C'):
        continue
    base = c['task'] + '_FF'
    p = {i: float(r['P0_MW']) for (j, i), r in loads.items() if j == base}
    x = dict.fromkeys(p, 0.0)
    for side, sign, rule in zip(('sending', 'receiving'), (-1, 1), c['allocation']):
        group = [i for i in c[side + '_loads'].split() if loads[base, i]['adjustable'] == '1']
        total = sign * float(c['target_MW'])
        for i in group:
            w = 1 / sum(p[j] for j in group) if rule == 'P' else p[i] / sum(p[j]**2 for j in group)
            x[i] = total * w
        assert abs(sum(p[i] * x[i] for i in group) - total) < 1e-12
    assert all(0.99 <= 1 + v <= 1.02 for v in x.values())
    gap = du = None
    if c['local_result'] == 'candidate':
        gap = max(abs((1 + x[i]) - float(loads[k, i]['factor_set'])) for i in p)
    if c['task'] == 'C04':
        du = 1e6 * sum(slope[i] * x[i] for i in slope)
    else:
        gaps.append(gap)
    factors = [1 + x[i] if i in x else None for i in ('L1', 'L2', 'L3', 'L4', 'L5', 'L6')]
    splits.append([k, *factors, gap, du])
write('Transfer_splits', 'configuration L1 L2 L3 L4 L5 L6 max_abs_factor_difference '
      'case4_predicted_change_1e-6_pu', splits)
print('Other transfers:', len(gaps), 'splits, largest absolute factor difference', max(gaps))

# At half-width d a local rule is feasible iff its finite threshold is <= d.
# Empty sets after removing the Bus 1 band remain infeasible at every width.
thresholds = {}
codes = {'none': 'FF', '13': 'PF', '24': 'FP', '13/24': 'PP'}
for r in read('Figure_5/allocation_voltage'):
    task = r['Task']
    pair = r['Loads with a common factor within each pair']
    lo, hi, minimum = (r['B1 ' + s + ' change (1e-6 p.u.)']
                       for s in ('minimum', 'maximum', 'minimum absolute'))
    if task == 'Transfer':
        k = 'C04_' + codes[pair]
    else:
        k = task + '_' + ('free' if pair == 'none' else pair)
    b = max(0., float(lo), -float(hi)) if lo else inf
    assert b == (float(minimum) if minimum else inf)
    assert (b <= band) == (configs[k]['local_result'] == 'candidate')
    thresholds[k] = b

buses = {r['configuration']: r for r in read('Allocations/Bus_voltages')
         if r['bus'] == 'V1' and r['configuration'] in thresholds}
assert len(thresholds) == 18 and len(buses) == 8
assert set(buses) == {k for k, b in thresholds.items() if b <= band}
intervals = []
loading = [k for k in thresholds if k.startswith(('Lower_', 'Higher_'))]
pairs = [k for k in loading if not k.endswith('_free')]
for name, keys in [('Lower pairs', [k for k in pairs if k.startswith('Lower_')]),
                   ('Higher pairs', [k for k in pairs if k.startswith('Higher_')]),
                   ('All loading pairs', pairs), ('Loading including free', loading),
                   ('Case 4', [k for k in thresholds if k.startswith('C04_')]),
                   ('All', list(thresholds))]:
    yes = [k for k in keys if thresholds[k] <= band]
    left = max(thresholds[k] for k in yes)
    right = min(thresholds[k] for k in keys if thresholds[k] > band)
    fixed = [1e6 * abs(float(buses[k]['AC_pu']) - float(buses[k]['reference_pu'])) for k in yes]
    intervals.append([name, len(keys), len(yes), left, right, max(fixed),
                      sum(thresholds[k] <= 19 for k in keys), sum(v <= 19 for v in fixed)])
write('Voltage_intervals', 'scope rules feasible_at_20 local_left_closed_1e-6_pu '
      'local_right_open_1e-6_pu fixed_AC_min_half_width_1e-6_pu '
      'local_feasible_at_19 fixed_AC_within_B1_at_19', intervals)

# For each recorded rerun distinguish the original absolute bounds from
# a band centred on a reference solved at the candidate's nodal tolerance.
repeats = []
targets = {'Loading target 1, tightened voltage': 'Lower_free',
           'Loading target 2, tightened voltage': 'Higher_free'}
for r in read('Study/numerical_precision'):
    if r['quantity'] != 'Bus 1 voltage':
        continue
    k = targets[r['candidate']]
    ref, lo, hi = (float(r['original_' + f]) for f in ('reference', 'lower_bound', 'upper_bound'))
    assert [ref, lo, hi] == [float(buses[k][f]) for f in ('reference_pu', 'lower_pu', 'upper_pu')]
    tol, repeat = float(r['nodal_tolerance_kVA']), int(r['repeat'])
    u, u0 = float(r['candidate_value']), float(r['recalculated_reference'])
    assert r['converged'] == 'True' and r['restoration'] == 'passed'
    if tol == 1:
        assert ref == u0 and u == float(buses[k]['AC_pu'])
    absolute = min(u - lo, hi - u)
    paired = min((u - u0) - (lo - ref), (hi - ref) - (u - u0))
    repeats.append([k, tol, repeat, u0, u, u - u0, absolute, paired])
observed = {row[0] for row in repeats if row[1] < 1}
for k in observed:
    schedule = sorted((row[1], row[2]) for row in repeats if row[0] == k)
    assert schedule == [(0.01, 1), (0.01, 2), (0.01, 3), (0.1, 1), (1.0, 1)]
write('Voltage_repeats', 'configuration nodal_tolerance_kVA repeat reference_pu AC_pu '
      'paired_change_pu original_band_margin_pu paired_band_margin_pu', repeats)

margins = []
for k, v in buses.items():
    ref, lo, hi, pred, ac = (float(v[f + '_pu']) for f in ('reference', 'lower', 'upper', 'predicted', 'AC'))
    assert isclose(1e6 * (hi - ref), band) and isclose(1e6 * (ref - lo), band)
    estimate = sum(slope[i] * (float(loads[k, i]['factor_set']) - 1) for i in slope)
    assert abs(estimate - (pred - ref)) < 1e-14 and pred == hi
    margin = min(ac - lo, hi - ac)
    c = configs[k]
    assert margin == float(v['margin_pu']) and c['AC_pass'] == '1'
    if k in loading:
        a, b, y = (float(c['line_' + f + '_pct']) for f in ('lower', 'upper', 'AC'))
        assert min(y - a, b - y) == float(c['line_margin_pp'])
    margins.append([k, thresholds[k], pred - ref, ac - ref, margin, c['line_margin_pp'],
                    'observed' if k in observed else 'unavailable'])
write('Voltage_margins', 'configuration local_min_abs_change_1e-6_pu predicted_change_pu '
      'AC_change_pu AC_margin_pu line_margin_pp tighter_nodal_tolerances', margins)
print('Bus 1 at 1 kVA:', len(margins), 'points, tighter tolerances available for', sorted(observed))

# Case 4. Start from exactly proportional changes on both sides at 0.50 MW.
# Exchange equal MW between loads, preserving each group's total.
P = data['base_P_MW']
S = data['responses']['B1_pu']['coefficients']
D = data['transfer_MW']
x = [-D/(P[0]+P[2]), D/(P[1]+P[3])]*2
rise = sum(a*b for a,b in zip(x,S))
gap = rise - band*1e-6
assert gap > 0
effects = []
for k in (0,1):
    i,j = k, k+2
    effect = S[j]/P[j]-S[i]/P[i]
    required = gap/effect
    available = min(P[j]*(1 + x[j] - data['factor_range'][0]),
                    P[i]*(data['factor_range'][1] - 1 - x[i]))
    effects.append(effect)
    print(f'Case 4, L{i+1} and L{j+1}: {effect*1e6:.6f} millionths p.u./MW, '
          f'{required:.7f} MW needed, {available:.7f} MW available under the factor bounds')
    if k==0:
        assert required < available
        for n in range(4):
            t = required if n==i else (-required if n==j else 0)
            assert abs(1+x[n]+t/P[n]-float(loads['C04_FP','L'+str(n+1)]['factor_set'])) < 1e-12
    else:
        assert required > available
print(f'Case 4, nominal voltage rise {rise*1e6:.6f} millionths p.u.; sensitivity ratio {effects[0]/effects[1]:.5f}')
for k in ('Lower_free','Higher_free'):
    dq=sum(float(r['Q_read_Mvar'])-float(r['Q0_Mvar']) for (v,i),r in loads.items() if v==k)
    print(f'{k}: total reactive demand change {dq:.7f} Mvar')
