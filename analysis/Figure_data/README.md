# Data for Figures 3–7

Run these commands from the `analysis` directory. The [requirements file](requirements.txt) lists the versions used for the figures.

```sh
python -m pip install -r Figure_data/requirements.txt
python Figure_data/plot_figures.py
```

The [plotting script](plot_figures.py) writes five vector PDFs to `article_figures/`. Use `--out` to choose another directory. Leave Python assertions enabled for the numerical checks.

| Output | Subject | Inputs |
|---|---|---|
| Figure_3.pdf | Cases 2 and 7 | [Load changes](Figure_3a_loads.csv) · [Voltage changes](Figure_3b_voltages.csv) |
| Figure_4.pdf | Line 1 loading targets | [Allocations and AC results](Figure_4_allocation.csv) |
| Figure_5.pdf | Cases 19 and 21 | [Generator outputs](Figure_6_outputs.csv) · [Line 2 checks](Figure_6_line_2.csv) |
| Figure_6.pdf | Case 5 under two control settings | [Voltage responses](../Operating_conditions/voltage_response.csv) · [Load inputs](../Operating_conditions/case5_q_loads.csv) · [AC observations](../Operating_conditions/case5_q_ac.csv) |
| Figure_7.pdf | Local voltage extrema | [Coefficients](../Figure_5/regional_inputs.json) · [Reference extrema](Figure_5_voltage.csv) |

## Figure 3

Panel (a) uses the active load inputs read back from the simulator in
Case 2. Each change is the stored value minus its reference. The script
sums the changes within each group before rounding the two labels.
Panel (b) converts the Case 7 limits and AC voltage changes from
10⁻⁴ p.u. in the CSV file to 10⁻⁶ p.u. in the plot.

## Figure 4

Each panel shows the changes in active demand at L1–L4 for one target
increase in Line 1 loading relative to the reference. The three bars at
each load correspond to the AC-verified allocations in
`Figure_4_allocation.csv`. The wider and tighter voltage bands at Bus 1
are coded as `basic` and `tightened` in the file. Under proportional
sharing, L1 and L3 share one factor and L2 and L4 share another.
Neither target yielded a proportional allocation within the tighter band.
The script checks the AC voltage changes and loading increases against
their limits. Table 5 reports the electrical results.

## Figure 5

The plotted changes in active and reactive injection come from
`Figure_6_outputs.csv` (original archive name). Case 19 uses the
corrected settings. Case 21 uses the accepted redispatch. Each
generator group contains two machines. Changes of less than 0.001 MW
or Mvar in magnitude are plotted without a numeric label.
`Figure_6_line_2.csv` contains the separate line measurements and
target bounds discussed in Section 5.3. They are not plotted.

## Figure 6

The [voltage response script](../Operating_conditions/plot_voltage.py) combines the original AC responses with the calculations under generator reactive power limits. The lower panels show local intervals, individual load allocations and recorded voltage drops for the 10.511 MW increase. The [case notes](../Operating_conditions/case5_q_limits.md) define the three allocations and both voltage criteria.

## Figure 7

The [Figure 7 script](../Figure_5/plot_voltage_limits.py) uses the archived
[linear programs](../Figure_5/allocation_voltage.py) and [coefficients](../Figure_5/regional_inputs.json).
It recalculates the minimum absolute voltage changes and checks all 18
rows against `Figure_5_voltage.csv` before saving the plot. Panel (a)
compares the six possible pairs at both
loading targets. The two additional rows with no shared factor are used
in the numerical checks. The dash for L1 and L2 represents blank extrema
in the CSV file. Neither target can be reached even with the Bus 1
voltage band removed. The zero for L3 and L4 at the lower target is an
attainable value. Panel (b) shows the four transfer rules. The two
equalities in the last row apply simultaneously with a separate scaling
factor for each pair. The dashed lines mark the limit of 20 × 10⁻⁶ p.u.

## Earlier plots

The archived [plot_cases.py](plot_cases.py) writes four PDFs to `reproduced_figures/`.
Its Figures 3 and 4 cover the first two subjects above. Its Figure_6.pdf
shows generator outputs (now Figure 5), and its Figure_5.pdf shows voltage
extrema (now Figure 7). The Case 5 comparison in Figure 6 appears only in
the current set. The archived CSV files retain their original names.
