# Proportional sharing within a load group

## Common factor

When the study requires a common factor for group $G$, choose an adjustable member $a$ as the reference and impose $\alpha_i=\alpha_a$ for every other adjustable member $i$ in the group. These equalities hold in both branches of Eq. (14). The group spread tolerance of $2\times10^{-7}$ in the [experimental setup](../experimental_setup.md) applies to the factors recovered from the stored load inputs in PowerFactory.

In [Case 14](case14_equality_control.md), for example, the comparison with the added equality uses identical commanded factors for L2 and L5. Their recovered factors differ by $3.20\times10^{-8}$.

## Permitted spread

If the study explicitly allows a spread $\epsilon_G$ among the factors, the condition is

$$
\max_{i\in G}\alpha_i-\min_{i\in G}\alpha_i\leq\epsilon_G.
$$

With $x_i=(\alpha_i-1)/s_{\alpha,i}$, the equivalent pairwise inequalities in Eq. (12) are

$$
-\epsilon_G\leq s_{\alpha,i}x_i-s_{\alpha,j}x_j\leq\epsilon_G,
\qquad i<j,\quad i,j\in G.
$$

The scale factors convert normalized changes back to differences in the load multipliers. In this case the solver can prefer equal factors and use the permitted spread if the preferred equalities cannot all be met. The required bounds and hard equalities remain in force.

## Numerical checks

The [13 checks](proportional_constraint_checks.csv) cover the full group spread, the two-member case, unequal scales and the other constraints in the numerical model. The synthetic tests use $\epsilon_G=0.001$. The quadratic program returns a common factor of 1.02 when the preferred equalities are feasible.
