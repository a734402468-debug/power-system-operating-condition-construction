# Preserving study-specific adjustment rules in LLM-assisted construction of power system operating points

This repository contains study requirements, selected model responses and power-flow results for the IEEE 118-bus system and a regional transmission grid in Northwest China.

In [Case 14](results/case14_equality_control.md), the combined demand of L2 and L5 falls by 0.20 MW. Requiring the same percentage reduction at both loads shifts 22.079 kW of the reduction from L5 to L2. Both allocations meet the electrical limits, but the sum of squared relative load changes rises by 5.91%. The [load settings](results/case14_load_adjustments.csv) give the six factors used in this calculation.

## Case records

The [experimental setup](experimental_setup.md) lists the reference inputs, equipment codes, model configurations and power-flow settings. The original task descriptions are in Chinese.

| Cases | Study | Data |
|---|---|---|
| 1–12 | Load redistribution, voltage control and line loading | [Requirements](requirements/main_cases.md) · [Four-model comparison](results/model_comparison.csv) · [Repeated runs](results/repeated_runs.csv) |
| 13–18 | Basic and linked formulations of the same request | [Requirements](requirements/paired_cases.md) · [Paired results](results/paired_requirements.csv) · [Example inputs and responses](examples/README.md) |
| 19–21 | Joint adjustment of generation and load | [Outcomes](results/generation_load_results.csv) · [Generator and load values](results/generation_load_values.csv) |

The [results index](results/README.md) explains the case identifiers and units, including how to distinguish a new power-flow calculation from reuse of a matching observation. The [precision study](results/numerical_precision.md) compares five fixed candidates at three nodal tolerances.

## Supplementary material

The following paths refer to the supplementary archive accompanying the manuscript.

| Comparison | Files in the supplement |
|---|---|
| Applying different sharing rules to the same AC-verified settings | `Allocations/Cross_acceptance.csv` and `allocation_comparison.py` |
| Voltage sensitivity and minimum voltage bands in Fig. 5 | `Figure_5/regional_inputs.json` and `Figure_5/allocation_voltage.py` |
| Three formulations of 16 transfer requests in Table 9 | `Formulations/Messages.jsonl`, `Formulations/Interface_responses.csv` and `Formulations/core_audit.py` |

The scripts use recorded inputs and results. Repeating the AC power flows requires the original PowerFactory projects, which are not distributed.
