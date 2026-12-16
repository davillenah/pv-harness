# Introduction

This report sizes the debt the plant can carry with the project finance method: the debt service follows, year by year, the cash flow available, so that it meets the coverage required both in the P50 and in the P90 production case. The terms of the debt are given by the lender or by the criterion stated; the economic data and the production come from PV-CR-10 and PV-CR-03.

# Design data

| Parameter | Value |
|------------|---------|
| Investment cost | @@CAPEX@@ |
| Annual operation and maintenance cost | @@OPEX@@ |
| Tariff per kWh | @@TARIFF@@ |
| One-year P90 / P50 production ratio | @@P90_RATIO@@ |
| Yearly interest rate | @@RATE@@ % |
| Tenor of the debt | @@TENOR@@ years |
| Minimum target coverage in P50, $DSCR_{50}$ | @@DSCR50@@ |
| Minimum target coverage in P90, $DSCR_{90}$ | @@DSCR90@@ |
| Largest gearing | @@GEARING_MAX@@ % |
| Source of the terms of the debt | @@SOURCE@@ |

# General calculation methodology

Where:

- $E_t$: P50 production of year $t$, with the degradation of PV-CR-03;
- $r_{90}$: ratio of the one-year P90 production to the P50;
- $T_t$: tariff of year $t$, with its escalation;
- $O$: annual operation and maintenance cost;
- $CFADS$: cash flow available for debt service;
- $SD_t$: debt service of year $t$, interest plus repayment;
- $i$: yearly interest rate; $n$: tenor in years.

$$
CFADS_{50,t} = E_t \, T_t - O \qquad CFADS_{90,t} = r_{90} \, E_t \, T_t - O
$$

$$
SD_t = \min\left(\frac{CFADS_{90,t}}{DSCR_{90}}, \frac{CFADS_{50,t}}{DSCR_{50}}\right) \qquad D = \sum_{t=1}^{n} \frac{SD_t}{(1+i)^t}
$$

The debt $D$ is capped by the largest gearing of the investment; when the cap acts, the service is reduced in the same proportion and the coverage exceeds its targets. The coverage of each year is $DSCR_t = CFADS_t / SD_t$. The model leaves out taxes, debt service reserves and working capital.

# Calculation

@@TABLE@@

# Results

| Result | Value |
|------------|---------|
| Debt the coverage targets allow | @@CAPACITY@@ |
| Debt adopted | @@DEBT@@ |
| Gearing | @@GEARING@@ % |
| Minimum coverage in P50 / P90 | @@MIN50@@ / @@MIN90@@ |
| Mean coverage in P50 / P90 | @@MEAN50@@ / @@MEAN90@@ |

# Conclusions

@@CONCLUSION@@

# References

- Reports PV-CR-03 (production) and PV-CR-10 (economic evaluation) of this project.
- Terms of the debt according to the source stated.

# Annexes

## Annex A - Input information

The terms of the debt are project inputs, with their source.
