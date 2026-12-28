# Reproducing the operating point comparisons

Run the commands below from the `analysis` directory. They read the archived model responses, device inputs and power-flow measurements. No connection to a language model or to PowerFactory is needed.

| Calculation | Command | Records |
|---|---|---|
| Construction outcomes and paired token totals | `python summarize.py` | [Case records](Study/Construction.csv) |
| Core requirements in Table 8 and alternative scoring rules | `python Formulations/core_audit.py` | [Transfer requests](Formulations/Transfer_requests.csv) and [evaluation criteria](Formulations/Core_audit.txt) |
| Cross-checks of the sharing rules | `python allocation_comparison.py` | [Allocation comparisons](Allocations/Allocation_comparison.txt) |
| Voltage sensitivity and margins | `python physical_sensitivity.py` | [Voltage calculations](Allocations/Voltage_sensitivity.txt) |
| First attempts and error replays in Table 4 and Section 5.1 | `python Operating_conditions/common_check.py` | [48 first attempts](Operating_conditions/Common_tasks.csv) |
| Both panels of Table 8 | `python Table_8/check_table8.py` | [Field judgments and denominators](Table_8/README.md) |
| Table 9, matched demand increases and regional transfers | `python Operating_conditions/check.py` | [Inputs and units](Operating_conditions/README.md) |
| Cases 5 and 14 with generator reactive power limits | `python Operating_conditions/check_q_limits.py` | [Reference conditions and voltage criteria](Operating_conditions/case5_q_limits.md) |

These commands use the Python standard library (3.9 or later). Leave Python assertions enabled. The allocation and physical sensitivity scripts regenerate tables in `Allocations/`.

For Figures 3–7, install the packages in [requirements.txt](Figure_data/requirements.txt) and run `python Figure_data/plot_figures.py`. The [figure notes](Figure_data/README.md) map the source files to each panel and describe the earlier `python Figure_data/plot_cases.py` command.

## Comparing allocations

The common checks cover group changes, total active demand, fixed inputs, load power ratios and electrical limits. For each sharing rule, the spread is calculated from the factors recovered from the simulator. Fixed loads count towards reference demand and are excluded from the spread. Applying a different rule to the same stored settings reuses the AC result. The number of comparisons can therefore exceed the number of power flows.

## Numerical resolution

For Cases 13–15, the signed transfer errors in watts in Table 7 are $10^6(\Delta P_A+D)$ and $10^6(\Delta P_B-D)$, with active power in MW. The [Case 14 comparison](../results/case14_equality_control.md) uses $10^6(1-\alpha_i)$ for the commanded reductions and $10^6J$ for the objective. The percentage change in the objective uses unrounded values. For Case 19, the Line 2 increment uses the candidate and reference flows calculated at the same nodal tolerance.

## Study

Construction.csv contains 87 independent starts. Cases 1–12 contribute
48 first runs (Table 4) and 24 further runs of Cases 2, 7 and 11. Cases
13–18 contribute 12 formulations in six pairs (Table 7). The three joint load
and generation tasks are Cases 19–21. A row is indexed by case,
configuration, form and run. The column case_key links to the original
case identifiers. The first run of a repeated case is already included
in Table 4. Count it once.

requirements_retained evaluates the first formulation. Code 1 denotes
agreement, 0 a discrepancy, U an unresolved relation and NA an unavailable
comparison. A preliminary failure or an incomplete answer can prevent
comparison but still counts as a failed attempt. first_completion requires
both an accepted formulation and a verified first operating point.
revised_requirements_retained applies to the eleven revised responses.
final_completion includes the permitted revision or numerical correction.
In Case 19 the correction changed the numerical settings alone.

Direct_solution.csv reports the first solution obtained by supplying
the study specification directly to the numerical procedure. J uses
Eq. (15) and the scales in Section 4.1. AC_pass refers to the first
candidate before correction. Discrepancies.csv covers the 14 first-run
formulations that failed a requirement in Cases 1–12. For this post hoc
comparison only, each formulation was evaluated as written. A candidate
was compared with the device inputs from the direct solution. AC_pass
records whether a matching archived observation satisfied the original
requirements. NA denotes no candidate or no matched observation. These
calculations do not change the completion counts.

Response_dictionary.txt describes the study clauses and response excerpts
for all 14 discrepancies and both formulations of Case 14. It also links
the nine local candidates to their direct solutions. Paired_tokens.csv
contains the five cases completed by both forms (Table 7). The percentage
reductions compare the sums across these five cases. Case 14 has only
one completion and is excluded from that calculation.

For the six growth responses in Cases 16–18, the initial implementation
omitted the implication in Eq. (9). The same corrected check was applied
to both forms before numerical solution. The responses were unchanged.

## Experimental conditions

The matched demand increases, individual adjustment limits, alternative
reference conditions and reactive power limit tests used DIgSILENT
PowerFactory 2025 SP2. The earlier 42 allocation configurations and the
precision tests on five candidates used PowerFactory 15.2.10.0.
The nominal nodal tolerance was 1 kVA. Section 4.2 specifies the repeated
calculations at tighter tolerances. An archived measurement is reused
only for a matching reference, network, controls, calculation settings
and candidate inputs.

All four models were accessed through their APIs with a limit of 4096
output tokens per request. DeepSeek and both Qwen configurations used
temperature zero, top-p one and reasoning disabled. GPT-6.1-SOL used
medium reasoning effort, with reasoning tokens counted toward the
output limit. The models received the same task data in independent
contexts. The prompts specified JSON without an API-enforced schema.

## Allocations

Physical_dictionary.txt describes the 42 allocation configurations, 32
AC observations, and 24 comparisons applying a different rule to stored
device settings. The seven transfer cases have four variants each.
The two line-loading targets have seven variants each. These contrasts
measure the effect of the allocation rule independently of LLM output.
Allocation_comparison.txt describes the complete comparison of the
26 verified transfer settings against the four rules for each task.
Voltage_sensitivity.txt explains the analytical allocations, local
voltage thresholds and margins at the recorded AC solutions.

## Formulations

Interface_dictionary.txt defines the 16 transfer requests and how the
responses were scored. Messages.jsonl provides the original messages in
Chinese and service-reported input and output token counts. Match the
messages and responses by request_id and interface. The 48 first responses
come from DeepSeek-V4-Pro. A planned second configuration did not connect
before generation and contributed no observations. The formulation
comparison uses only the responses received. The token counts include
all 16 outputs per form, irrespective of format or correctness.
Core_audit.txt defines the primary comparison and the additional
interpretations of MW and free allocation. These checks use the same
48 responses. Table 8 gives the original scores and a separate comparison
with a relaxed format.

## Figure 7

regional_inputs.json specifies the affine responses in the order L1–L4.
A unit factor corresponds to the reference input. The input and voltage
data describe the local model. The full regional network and proprietary
simulator are not part of this repository.

Run `python Figure_5/plot_voltage_limits.py` to recalculate all 18 extrema
and draw Figure 7 in `article_figures/`. Run `python Figure_5/allocation_voltage.py`
for the earlier layout and a new CSV of the extrema. The directory name Figure_5 is retained for compatibility. The earlier script writes allocation_voltage.csv
and allocation_voltage.pdf alongside itself. It also reports the loading
ceiling for L1–L2 and the exchange sensitivities in Case 4. A blank
extremum indicates that the other constraints remain infeasible after
the Bus 1 voltage band is removed. Values in this figure are predictions
of the local model. The AC measurements are in Allocations.
