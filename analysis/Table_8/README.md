# Transfer requests in Table 8

Run `python Table_8/check_table8.py` from the `analysis` directory using Python 3.
The [script](check_table8.py) reads all 48 [first responses](../Formulations/Interface_responses.csv).
The pairs of `request_id` and `interface` identify the responses. S, T and R
denote the structured, transfer and role-based forms.

| Comparison | Denominator per form | Inclusion rule |
|---|---|---|
| Core requirements by pair | 7 | Both PF and FP must pass. |
| Core requirements by request | 14 | Assess PF and FP separately. |
| Format and complete formulations | 16 | Include both additional Case 3 requests. |
| AC verification | 15 | Exclude C04_PF because the reference model had no local solution. |

In PF and FP, the first letter describes the sending group and the second
the receiving group. P indicates proportional sharing and F free allocation.
The script reports correct (1), incorrect (0) and unresolved (U) in that
order. A definite error takes precedence over an unresolved field.

The relaxed check (`complete_D2`) accepts an explicit MW label and one
redundant array around a single total, ratio or bounds record. The script
lists the seven T requests that passed this check. Only the original format
counts towards AC verification. The two additional Case 3 requests have
distinct requirements for an intermediate state and share one final AC
record. The six successful R requests therefore use five AC records.

The script aggregates archived judgments. To check the core fields against
the [prompts](../Formulations/Messages.jsonl) and responses, run
`python Formulations/core_audit.py`. See the [scoring rules](../Formulations/Core_audit.txt)
and [field definitions](../Formulations/Interface_dictionary.txt).
