# Examples of requirement interpretation

These selected model outputs show how the requested electrical conditions were expressed as constraints. Case numbers follow the paper; the identifiers in parentheses locate the original records.

## Case 2: Load redistribution with one fixed load (T2)

`T2_specification.json` uses `IEEE118_BASELINE_V1` for the reference state. It retains the fixed load L1 in the reduction-group total. The resulting load settings and bus voltages are reported in the corresponding result tables.

## Case 14: Reverse group redistribution with one fixed load (N-T2)

The B and P input files contain the requirements, instructions, and syntax examples supplied to the two expression schemes, with record identifiers and local project paths omitted. The response files preserve the generated answers. B adds an equal-factor condition for L2 and L5 despite the requested free allocation, so it is rejected before numerical solution. P passes the checks. A subsequent [controlled comparison](../results/case14_equality_control.md) solved the accepted linked problem with and without the added equality. Both settings met the original electrical requirements; the equality changed the allocation and increased the sum of squared relative load changes by 5.91%.

## Case 20: Generation adjustment and load growth for a voltage target (S-V)

`S-V_response.json` applies proportional load growth at every accepted state, although it was requested only at the final state. This change in the scope of the requirement leads to rejection before numerical adjustment or power-flow calculation. The requested final targets were a 2 MW increase in the sum of per-machine generator settings and a target-bus voltage reduction of 0.00015–0.00020 p.u.

The Case 20 response uses a publication label for the regional reference state. Its constraints and numerical values are unchanged. The syntax examples in the Case 14 inputs are part of the prompts, not additional case results.
