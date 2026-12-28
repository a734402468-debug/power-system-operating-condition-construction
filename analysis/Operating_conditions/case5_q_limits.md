# Reactive power limits in Cases 5 and 14

Run `python check_q_limits.py` from `analysis/Operating_conditions/`. Use
`python check_q_limits.py --csv > case5_q_summary.csv` for one row per planned
comparison, or import `summarize()` from the script. It uses only the Python 3
standard library. It evaluates recorded power flows, without running a simulator.

## Observations

- [case5_q_loads.csv](case5_q_loads.csv) gives the six load readbacks in MW and Mvar for five
  references and 29 tested combinations of reference, increment and allocation.
  The same settings were used at both tolerances. `L4_set_change_MW` is the
  requested increment at L4 before rounding in the simulator.
- [case5_q_ac.csv](case5_q_ac.csv) contains 20 reference solutions, 30 perturbations and 100
  planned evaluations, of which 98 were run. The two rows marked `empty` represent
  the same missing allocation at the two nodal tolerances. `q_limits` denotes
  the generator reactive power limit option in PowerFactory 2025 SP2.
  `Base` is the reference. For each `Step`, one load increased by 0.5% at
  fixed Q/P. A zero in `increase_MW` for these rows denotes no prescribed
  aggregate target. The perturbations with limits off come from the earlier
  reference sweep. The script compares the 20 matching results at 1 kVA with
  `voltage_response.csv` when present.
- [case14_q_limits.csv](case14_q_limits.csv) gives four observations at the original reference with
  limits enabled. It uses the same base loads and reference voltages as Case 5.
  FF permits free allocation on both sides. PF requires proportional sharing
  on the sending side. Both retain the original 200 kW transfer. The 110 kW
  screen compares the largest measured change with the limit and the necessary
  sending-side bound. A witness establishes feasibility. A bound above the
  limit excludes every allocation under that rule.

U1 to U6 are monitored voltage magnitudes in p.u. U2 and U3 correspond to buses
101 and 102. Slack columns give the balancing generator output. The additional
monitored generator has an upper limit of 155 Mvar. Its output illustrates the
effect of the control option and is not a network-wide security test.

## Case 5 results

The two nominal increases are 10.51133945811713 and 11.099548646622157 MW.
Separate uses the independent allocation selected with the limit option off.
Common ties the growth rates of L1, L2 and L4. Reallocated uses the midpoint
of the independent interval recomputed with limits on. L1 and L2 always share
one growth rate. The other three loads stay fixed.

`L4_low_MW` and `L4_high_MW` refer to the full local interval when L4 can
grow independently. The interval follows from the 1 kVA perturbations in
the corresponding control mode. The 0.01 kVA run checks the same settings.
An empty interval precludes selecting a new midpoint. The other two settings
are still evaluated. The output distinguishes the nominal L4 increment from
the measured L4 increment and the measured changes in total P and Q.

Voltage drops are positive for a decrease. All drop and margin columns use
units of 10^-6 p.u. The required drop at bus 101 is 1000 to 1500. Changes at
bus 102 are bounded by ±2000 and at each other monitor by ±5000.
`AC_margin_micro_pu` measures the smallest signed distance to the six bands
relative to the corresponding reference at the same tolerance and control mode.
`fixed_margin_micro_pu` instead holds the absolute endpoints from the original
1 kVA calculation for each reference with limits off.

The pass label requires the relative voltage targets and the reference generator
bounds of 0 to 1000 MW and −67 to 200 Mvar, with the load checks in the script.
All tested voltage decisions agree at both tolerances. At light load and
11.100 MW with limits on, the retained Separate allocation has slack reactive
outputs of 200.0 and 200.00000000000003 Mvar. The strict comparison changes
the task label at 0.01 kVA even though both voltage margins are positive.
