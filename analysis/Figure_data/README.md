# Data for Figures 3–5 and 7

Run `python Figure_data/plot_cases.py` from the `analysis` directory.
The script reads the recorded measurements, recomputes the extrema for Figure 7 and writes four vector PDFs to `reproduced_figures/`.
Use `--out` for a different output directory. The [requirements file](requirements.txt) lists the versions of Matplotlib, NumPy and SciPy used for these plots.

The archived script and CSV files retain their original file names. Match each output by subject before preparing the article.

| Current figure | File written by the archived script | Quantity |
|---|---|---|
| 3 | Figure_3.pdf | Load and voltage changes |
| 4 | Figure_4.pdf | Redistribution under voltage limits |
| 5 | Figure_6.pdf | Generator and balancing source outputs |
| 7 | Figure_5.pdf | Locally attainable voltage changes |

Figure 6 in the current article uses a separate comparison of demand growth. The archived Figure_6.pdf shows generator outputs.

## Figure 3

Panel (a) uses the active load inputs read back from the simulator in
Case 2. Each change is the stored value minus its reference. The script
sums the changes within each group before rounding the two labels.
Panel (b) converts the Case 7 limits and AC voltage changes from
10⁻⁴ p.u. in the CSV file to 10⁻⁶ p.u. in the plot.

## Figure 4

The rows describe two line-loading targets. The columns L1–L4 give
active load changes in MW from the stored inputs. The proportional
case uses L1–L3 and L2–L4 with a separate factor for each pair.
Neither tightened proportional case yielded a candidate. The NA entries
therefore have no corresponding AC observation. The upper limit in
panel (c) applies to the tightened voltage band. Voltage changes and
limits are converted from 10⁻⁵ p.u. to 10⁻⁶ p.u. Panel (d) plots
100 × (AC loading / reference loading − 1). The three results for
each target are offset vertically to show nearly identical values.

## Figure 5

The source files retain their original names, `Figure_6_outputs.csv` and `Figure_6_line_2.csv`.
The observations correspond to the corrected Case 19 operating point
and the accepted Case 21 operating point. Both panels show changes in
aggregate AC outputs. Positive changes denote increased injection.
The markers include observations smaller than 0.001 in magnitude,
which have no numeric label. The Line 2 table converts the active
power increment from MW to kW and the loading increment from percentage
points to 10⁻³ percentage points. Values are compared before rounding.

## Figure 7

The archived files Figure_5/allocation_voltage.py and Figure_5/regional_inputs.json supply
the optimization model and coefficients. The script recalculates the
minimum absolute voltage changes, checks all 18 rows against
Figure_5_voltage.csv, then saves the plot. A blank indicates an empty
local feasible set even with the Bus 1 voltage band removed. Zero is
an attainable value. The displayed limit is 20 in units of 10⁻⁶ p.u.
