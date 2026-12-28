# Faithful construction of power system operating conditions from study requirements

This repository contains study requirements, selected model responses and power-flow results for a modified IEEE 118-bus system and a regional transmission grid. Regional equipment labels are local to the study.

In [Case 14](results/case14_equality_control.md), the combined demand of L2 and L5 falls by 0.20 MW. Requiring the same percentage reduction at both loads shifts 22.079 kW of the scheduled reduction from L5 to L2. Both allocations meet the electrical limits, but the sum of squared relative load changes rises by 5.91%. The [load settings](results/case14_load_adjustments.csv) give the six factors used in this calculation.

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
| Three formulations of 16 transfer requests in Table 8 | [Model inputs](analysis/Formulations/Messages.jsonl) · [Responses](analysis/Formulations/Interface_responses.csv) | [Scoring rules](analysis/Formulations/Core_audit.txt) · [Recalculation](analysis/Formulations/core_audit.py) |
| Figures 3–5 and 7 | [File names, measurements and units](analysis/Figure_data/README.md) | [Plotting script](analysis/Figure_data/plot_cases.py) |
