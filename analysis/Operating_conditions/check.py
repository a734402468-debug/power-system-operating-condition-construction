"""Recalculate the comparisons in Sections 5.5, 5.6, 5.7 and 6.3."""
from pathlib import Path
from collections import Counter
import csv
import math
if not __debug__:
    raise RuntimeError('Run without -O so all checks are active.')
folder = Path(__file__).resolve().parent


def read(name):
    with (folder / (name + '.csv')).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


limits = read('adjustment_limits')
assert {int(r['case']) for r in limits} == {1, 2, 4, 13, 14, 15}
assert len(limits) == 6
for side in ('A', 'B'):
    separated = []
    for row in limits:
        total = float(row[side + '_total_adjustable_MW'])
        largest = float(row[side + '_largest_MW'])
        net = float(row['D_kW']) / 1000 - float(row['tolerance_MW'])
        spread = float(row['factor_spread'])
        # For a positive reference load, the bound is nondecreasing in its size.
        lower = largest / total * max(0, net - (total - largest) * spread) * 1000
        assert math.isclose(lower, float(row[side + '_lower_kW']), abs_tol=1e-8)
        peak = float(row['verified_peak_kW'])
        if peak < lower:
            separated.append(int(row['case']))
        if row['case'] == '14' and side == 'A':
            assert peak <= 110 < lower
    assert len(separated) == {'A': 6, 'B': 4}[side]
    print('Nonempty intervals for side', side, sorted(separated))

# Round the measured peaks up and the necessary adjustments down.
print('Table 9. Case, transfer, verified peak, sending and receiving bounds (kW)')
for row in limits:
    peak = math.ceil(float(row['verified_peak_kW']) * 1000) / 1000
    a, b = [math.floor(float(row[side + '_lower_kW']) * 1000) / 1000 for side in 'AB']
    print(row['case'], float(row['D_kW']), f'{peak:.3f}', f'{a:.3f}', f'{b:.3f}')

growth = read('matched_growth')
assert len(growth) == len({(r['case'], r['increase_MW']) for r in growth}) == 29
counts = Counter()
for r in growth:
    flags = tuple(int(r[q + '_met']) for q in ('separate', 'common'))
    assert flags == tuple(int(float(r[q + '_margin_micro_pu']) >= 0)
                          for q in ('separate', 'common'))
    counts[flags] += 1
assert counts == {(1, 1): 10, (1, 0): 18, (0, 0): 1}
print('Matched increases by outcome (separate, common)', dict(counts))

regional = read('regional_transfer')
assert len(regional) == len({r['reference'] for r in regional}) == 5
upper = max(max(float(r[key]) for key in ('PP_400_peak_kW', 'FP_500_peak_kW')) for r in regional)
lower = min(float(r['PF_500_lower_kW']) for r in regional)
assert upper < 346 < 417 < lower
assert all([int(r[key]) for key in ('PF_passed', 'FP_passed', 'PF_wide_passed',
                                    'FP_wide_passed', 'points_per_rule')] == [0, 4, 17, 17, 17]
           for r in regional)
print('Case 4 across five reference conditions, kW', upper, lower)

response = read('voltage_response')
assert len(response) == 60
case5 = [r for r in response if r['case'] == '5']
assert len({(r['reference'], r['increase_MW'], r['growth_rates']) for r in case5}) == 50
anchor = [r for r in case5 if round(float(r['increase_MW']), 3) == 11.100]
common = [r for r in anchor if r['growth_rates'] == 'Common']
assert len(common) == 5
assert len({(r['change_P_MW'], r['change_Q_Mvar']) for r in common}) == 1
margins = {r['reference']: float(r['AC_margin_micro_pu']) for r in common}
assert margins['Light load'] < 0 < margins['Heavy load']
assert all(float(r['AC_margin_micro_pu']) > 0 for r in anchor if r['growth_rates'] == 'Separate')
print('Case 5 common-rate margins in micro p.u.', margins)
r, = [r for r in response if r['case'] == '17' and r['growth_rates'] == 'Separate'
      and round(float(r['increase_MW']), 3) == 26.736]
assert float(r['predicted_drop_micro_pu']) < 900 < float(r['AC_drop_micro_pu'])
print('Case 17 predicted and AC voltage drops in micro p.u.', r['predicted_drop_micro_pu'], r['AC_drop_micro_pu'])

# Section 5.5. The unrestricted and sharing formulations both have AC solutions
# without the common cap. A witness and a necessary bound bracket the two infima.
case14, = [r for r in limits if r['case'] == '14']
m = float(case14['verified_peak_kW'])
bound = float(case14['A_lower_kW'])
assert bound - m >= 25
conservative = (math.floor(bound * 1000) - math.ceil(m * 1000)) / 1000
assert conservative >= 25
print('Case 14 lower bound on the increase in the required peak (kW), rounded conservatively', conservative)

# Compare the active and reactive increments of each load, using stored values.
increments = read('case5_increments')
assert len(increments)==30
assert {r['reference'] for r in increments} == set(margins)
vectors=[]
for row in common:
    by_load={r['load']:(float(r['delta_P_MW']),float(r['delta_Q_Mvar']))
             for r in increments if r['reference']==row['reference']}
    assert set(by_load)=={'L'+str(k) for k in range(1,7)}
    vectors.append(tuple(sorted(by_load.items())))
    for idx,col in enumerate(('change_P_MW','change_Q_Mvar')):
        assert abs(sum(d[idx] for d in by_load.values())-float(row[col]))<1e-10
assert len(set(vectors))==1
print('Case 5 equal per-load P and Q increments across all five references.')

# Voltage comparison in the abstract. Each reference contributes a matched pair.
paired = [r for r in case5 if round(float(r['increase_MW']), 3) == 10.511]
assert len(paired) == 10
for name in margins:
    pair = {r['growth_rates']:float(r['AC_margin_micro_pu'])
            for r in paired if r['reference']==name}
    assert pair['Common'] < 0 < pair['Separate']
print('Case 5, 10.511 MW across the five references. Separate 5/5, common 0/5.')
# The high target in Table 5 has two voltage bands under free allocation.
with (folder.parent/'Figure_data'/'Figure_4_allocation.csv').open(encoding='utf-8', newline='') as f:
    bands = {r['voltage_band']: float(r['B1_AC_delta_U_1e-5_pu'])
             for r in csv.DictReader(f) if r['target'] == '2' and r['allocation'] == 'free'}
print('Relative reduction of the voltage rise in Table 5 (%)',
      round((1 - bands['tightened'] / bands['basic']) * 100, 3))
