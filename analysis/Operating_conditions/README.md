# Operating conditions and individual limits

Run these commands from the `analysis` directory. The first three use the
Python standard library. The [figure instructions](../Figure_data/README.md)
list the plotting packages. The scripts use recorded power flows.

| Command | Result |
|---|---|
| `python Operating_conditions/common_check.py` | Table 4 counts and the 14 error replays in Section 5.1 |
| `python Operating_conditions/check.py` | Table 9, matched growth, regional transfers and the Case 17 voltage comparison |
| `python Operating_conditions/check_q_limits.py` | Cases 5 and 14 at nodal tolerances of 1 and 0.01 kVA |
| `python Operating_conditions/plot_voltage.py --out article_figures` | Figure 6, including the two panels with reactive power limits enforced |

## First attempts

[Common_tasks.csv](Common_tasks.csv) summarizes the 48 first attempts in
[Construction.csv](../Study/Construction.csv) and their [error replays](../Study/Discrepancies.csv).
M1 to M4 follow Table 4 in order. They denote DeepSeek-V4-Pro,
Qwen3.5-122B-A10B, Qwen3.5-35B-A3B and GPT-6.1-SOL.
`NA` in `first_model_correct` indicates an incomplete response or failure
of a preliminary check. Replays do not change acceptance. In Case 5,
`different_inputs` describes the original model response. The separate
voltage comparisons below use controlled changes in demand.

## Transfers and adjustment limits

[adjustment_limits.csv](adjustment_limits.csv) covers the six transfers
with free allocation on both sides. A denotes the sending group and B the
receiving group. The largest reference demand and adjustable total in each
group enter the lower bound in Eq. (19). The verified peak comes from one
AC-verified allocation. Table 9 rounds the peak up and each lower bound
down to the nearest 0.001 kW.

[regional_transfer.csv](regional_transfer.csv) gives the peaks and bounds
for Case 4 under five reference conditions. P denotes proportional sharing
and F free allocation, with the sending group first. The numbers 400 and
500 in the column names are transfer amounts in kW. Counts refer to 17
sampled allocations per rule at 500 kW. The wider voltage band applies
to the same solutions.

## Matched demand increases

[matched_growth.csv](matched_growth.csv) records 29 comparisons at the original
references. Each margin is the smallest signed distance from a specified
voltage limit. Zero or a positive value is within the band. The two outcome
columns use 1 for a setting that met the requirements and 0 otherwise.

[voltage_response.csv](voltage_response.csv) gives AC results and local predictions.
Case 5 has five increases at each of five reference conditions under both
rules. Case 17 contributes five pairs under generation redispatch. Drops
and margins use units of 10⁻⁶ p.u. The column `increase_MW` is the target.
The last two columns give measured changes relative to each reference.
[case5_increments.csv](case5_increments.csv) gives the individual changes
in active and reactive demand for Case 5 at 11.100 MW under a common
growth rate.

See the [reactive power data dictionary](case5_q_limits.md) for the Case 5
and Case 14 measurements, control settings and untested allocations.
