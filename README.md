# Toward Reproducible Simulation Studies: Faithful Construction of Power-System Operating Conditions from Study Requirements

This repository contains study requirements, selected model responses and power-flow results for a modified IEEE 118-bus system and a regional transmission grid. Regional equipment labels are local to the study.

In the [regional transfer study](analysis/Operating_conditions/regional_transfer.csv), the two sharing rules allow the same allocation at 0.40 MW. At 0.50 MW, only the rule allowing independent load reductions meets a uniform adjustment limit of 346–417 kW per load. This result holds for the five reference conditions in the study.

[Case 14](results/case14_equality_control.md) illustrates the distinction between the adjustment chosen by the optimizer and the smallest adjustment capacity needed to meet a target. For a transfer of 200 kW, the two optimized allocations have the same peak adjustment. With an additional 110 kW limit per load, independent reductions allow the transfer and proportional reductions preclude it. The [original load settings](results/case14_load_adjustments.csv) and [bounds for six transfers](analysis/Operating_conditions/adjustment_limits.csv) give the two comparisons. Both studies introduce the uniform limits to compare sharing rules.

## Case records

The [experimental setup](experimental_setup.md) lists the reference inputs, equipment codes, model configurations and power-flow settings. The original task descriptions are in Chinese.

| Cases | Study | Data |
|---|---|---|
| 1–12 | Load redistribution, voltage control and line loading | [Requirements](requirements/main_cases.md) · [Four-model comparison](results/model_comparison.csv) · [Repeated runs](results/repeated_runs.csv) |
| 13–18 | Basic and linked formulations of the same request | [Requirements](requirements/paired_cases.md) · [Paired results](results/paired_requirements.csv) · [Example inputs and responses](examples/README.md) |
| 19–21 | Joint adjustment of generation and load | [Outcomes](results/generation_load_results.csv) · [Generator and load values](results/generation_load_values.csv) |

The [results index](results/README.md) explains the case identifiers and units, including how to distinguish a new power-flow calculation from reuse of a matching observation. The [precision study](results/numerical_precision.md) compares five fixed candidates at three nodal tolerances.

## Data and calculations

The [analysis directory](analysis/README.md) contains the observations and scripts used to reproduce the comparisons. The scripts run offline. Repeating the original AC power flows requires the PowerFactory network projects, which are not distributed.

| Study | Data | Calculation |
|---|---|---|
| Differences between generated and reference constraints | [Requirements and responses](analysis/Study/Response_evidence.csv) · [Excerpts](analysis/Study/Response_excerpts.jsonl) | [Case outcomes](analysis/summarize.py) |
| Applying alternative sharing rules to AC-verified settings | [Cross-checks](analysis/Allocations/Cross_acceptance.csv) · [Device settings](analysis/Allocations/Load_settings.csv) | [Allocation comparison](analysis/allocation_comparison.py) |
| Voltage response and minimum voltage bands in Fig. 7 | [Local network coefficients](analysis/Figure_5/regional_inputs.json) · [Voltage margins](analysis/Allocations/Voltage_margins.csv) | [Voltage extrema](analysis/Figure_5/allocation_voltage.py) · [Sensitivity analysis](analysis/physical_sensitivity.py) |
| First attempts and revised outcomes in Table 4 | [48 trials](analysis/Operating_conditions/Common_tasks.csv) | [Count by model and task](analysis/Operating_conditions/common_check.py) |
| Three formulations of 16 transfer requests in Table 8 | [Model inputs](analysis/Formulations/Messages.jsonl) · [Responses](analysis/Formulations/Interface_responses.csv) | [Scoring rules](analysis/Formulations/Core_audit.txt) · [Core requirements](analysis/Formulations/core_audit.py) · [Both panels](analysis/Table_8/check_table8.py) |
| Adjustment limits in Table 9 and matched demand increases | [Operating conditions](analysis/Operating_conditions/README.md) | [Limits and voltage margins](analysis/Operating_conditions/check.py) |
| Generator reactive power limits in Cases 5 and 14 | [Controls and measurements](analysis/Operating_conditions/case5_q_limits.md) | [AC checks at two tolerances](analysis/Operating_conditions/check_q_limits.py) |
| Figures 3–7 | [File names, measurements and units](analysis/Figure_data/README.md) | [Current figures](analysis/Figure_data/plot_figures.py) · [Earlier plots](analysis/Figure_data/plot_cases.py) |

To draw Figures 3–7, run these commands from the repository root. The plotting script writes five PDFs to `analysis/article_figures/`.

```sh
python -m pip install -r analysis/Figure_data/requirements.txt
python analysis/Figure_data/plot_figures.py
```
