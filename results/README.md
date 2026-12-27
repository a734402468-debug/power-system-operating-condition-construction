# Results and evaluation

The [experimental setup](../experimental_setup.md) describes the calculation environment, model settings, and equipment labels. The tables retain the original case identifiers. The following key maps them to the manuscript.

| Cases | Identifiers | Study |
|---|---|---|
| 1–4 | `T1`–`T4` | Load transfer |
| 5–8 | `V1`–`V4` | Voltage reduction by load growth |
| 9–12 | `L1`–`L4` | Increased line loading |
| 13–15 | `N-T1`–`N-T3` | Transfer with revised groups or fixed members |
| 16–18 | `N-V1`–`N-V3` | Load growth with voltage limits |
| 19–21 | `S-T`, `S-V`, `S-L` | Joint adjustment of generation and load |

The `case` or `task` column identifies the study. In equipment columns, L1 denotes a load and V1 a monitored bus.

## Files

| Files | Content |
|---|---|
| `model_comparison.csv` | Twelve main cases for each of the four API model configurations |
| `repeated_runs.csv` | Three runs each for Cases 2, 7, and 11 (archived as T2, V3, and L3); run 1 is included in the main results |
| `load_adjustments.csv`, `bus_voltages.csv`, `line_loading.csv` | Numerical and AC results for the main examples and load-allocation comparison |
| `paired_requirements.csv` | Outcomes and per-response token usage for the six additional B/P pairs (Cases 13–18) |
| `paired_load_adjustments.csv`, `paired_voltages.csv`, `paired_electrical_checks.csv` | Load settings, voltages, and requirement checks for the eleven accepted specifications |
| [`case14_equality_control.md`](case14_equality_control.md), `case14_equality_control.csv`, `case14_load_adjustments.csv`, `case14_voltages.csv` | Controlled addition of an equal-factor constraint to the accepted Case 14 problem |
| `generation_load_results.csv`, `generation_load_values.csv` | Generation–load outcomes and electrical values, including the initial and corrected results for Case 19 (S-T) |
| `power_flow_settings.csv` | Recorded simulator options used for sensitivity preparation and power-flow verification |
| [`numerical_precision.csv`](numerical_precision.csv), [`numerical_precision.md`](numerical_precision.md) | Fixed-candidate results at 1, 0.1, and 0.01 kVA nodal tolerances, including the original Case 12 boundary failure |
| [`proportional_constraints.md`](proportional_constraints.md) | Equivalent proportional constraints and numerical assembly checks |
| [`computational_costs.md`](computational_costs.md) | Generation usage and numerical calculation counts for the experiments listed here. Token counts for the separate 16-request comparison are in the [model inputs](../analysis/Formulations/Messages.jsonl). |

## Table notation

In [paired_electrical_checks.csv](paired_electrical_checks.csv), the load keys in `actual` use the same L1–L6 codes as `objects`. They identify the IEEE 118-bus loads in [load_adjustments.csv](load_adjustments.csv). The stored values, residuals and acceptance decisions are unchanged.

In `paired_requirements.csv`, B denotes the basic form and P the linked form. In the loading tables, `H1` and `H2` identify the lower and higher targets. The suffixes `basic` and `voltage` distinguish the original and tighter voltage bands. E denotes the generated requirements, D the reference requirements and R the prescribed proportional allocation. In the separate transfer experiment in Table 9, R denotes the role-based form. The files for that experiment are in the [transfer records](../analysis/Formulations/).

`True` and `False` denote the recorded result of a check. `certified` denotes an accepted requirement specification; `passed` denotes successful physical verification. Empty cells indicate that a quantity was not reported or a stage was not reached. `no_candidate` means that the local numerical problem produced no candidate; it does not establish global AC infeasibility.

## Requirement checks

For Table 3, group [model_comparison.csv](model_comparison.csv) by `model`. Count `first_requirements=certified` for formulation fidelity, `first_completion=True` for a verified first candidate from an accepted formulation and `final_completion=True` for completion after any permitted revision. Across the four models these counts are 28, 26 and 29 out of 48. Run 1 in [repeated_runs.csv](repeated_runs.csv) is already included.

In `paired_requirements.csv`, `automatic_semantic` preserves the original automated score, while `semantic` includes an additional equivalence check before numerical construction. This check compares normalized generated and reference constraints under the existing equivalence rules. For the six load-growth responses, loads already required to remain fixed retain their reference Q/P when both active and reactive inputs are fixed. Recognizing this implication under the prescribed tolerances accounts for the differences between the two columns. The generated answers were unchanged.

In [generation_load_results.csv](generation_load_results.csv), `first_physical` records the first candidate that reached AC verification. In Case 19 the first candidate missed the flow target and a numerical correction brought it within bounds. Case 20 failed the requirement check before a candidate was calculated. In Case 21 the specification was revised once before the first candidate was calculated, so `first_physical=passed` refers to the revised formulation.

## Physical observations and token counts

In the paired results, `shared=True` identifies reuse of the other expression's physical observation when the same request produced identical device settings. The eleven accepted specifications are supported by six independent new physical observations and five paired reuses.

The eighteen GPT-6.1-SOL runs used two new independent physical observations and sixteen historical observations. Repeated model generations and shared observations are counted separately from independent power-flow calculations.

The paired token comparison uses the five requests for which both expressions passed the requirement check; Case 14 (N-T2) is excluded. In `paired_requirements.csv`, select tasks for which both B and P have `semantic=certified`, then sum their token counts separately. The output totals are 9,864 for B and 4,290 for P; input plus output totals are 39,402 and 30,245. These give reductions of 56.51% and 23.24%, respectively. Input and output tokens are service-reported usage, rather than measurements of monetary cost or human effort.

## Electrical quantities

In `generation_load_values.csv`, generator setting values are per machine, whereas actual generator outputs are aggregate values. Column units distinguish MW, Mvar, p.u., loading percentages, and changes in percentage points.

