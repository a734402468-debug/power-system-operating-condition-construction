# Case 14. Effect of requiring equal load factors

The [study request](../requirements/paired_cases.md#case-14-reverse-group-redistribution-with-one-fixed-load) transfers 0.20 MW from L2, L3 and L5 to L1, L4 and L6. L3 stays fixed. The basic formulation added the condition $\alpha_2=\alpha_5$ even though L2 and L5 could share the reduction freely. The requirement check rejected that formulation before numerical solution.

## Allocation comparison

To isolate the effect of this equality, the two calculations in Section 5.5 start from the accepted linked formulation. Column A uses the original constraints. Column B adds only $\alpha_2=\alpha_5$. These letters identify the columns in the [load data](case14_load_adjustments.csv). Both solutions attain the nominal transfer.

| Quantity | A · Free allocation | B · Equal factors for L2 and L5 |
|---|---:|---:|
| L2 factor | 0.9974420644 | 0.9963742421 |
| L5 factor | 0.9957339699 | 0.9963742421 |
| Sum of squared relative load changes | 2.6229843705 × 10⁻⁵ | 2.7780036697 × 10⁻⁵ |
| Original electrical requirements | Passed | Passed |

For each column, sum the squared deviations of the six commanded factors from one. Multiplying the two sums by $10^6$ gives 26.230 and 27.780 as reported in Section 5.5. The relative increase calculated from the unrounded sums is 5.91%. The extra constraint shifts 22.079 kW of the scheduled reduction from L5 to L2. The other four factors are unchanged.

The inputs for A match those of the original linked solution, so A uses the same AC result. B required a new power flow. The commanded factors for L2 and L5 in B are equal, and the factors recovered from the stored inputs differ by $3.20\times10^{-8}$. Restoring the original inputs and calculation settings reproduced the recorded reference results. Table 7 counts the original formulations. The basic form completed five of the six cases and the linked form completed all six.

## Records

- [Comparison summary](case14_equality_control.csv) gives the solution branch, objective values and AC outcomes.
- [Device settings](case14_load_adjustments.csv) list the commanded and stored active and reactive inputs of each load in MW and Mvar.
- [Bus voltages](case14_voltages.csv) give predicted and AC values in p.u. for IEEE buses 100–105, labelled V1–V6.
- The [calculation counts](computational_costs.md) include the two numerical solutions and the additional AC calculation sequence.
