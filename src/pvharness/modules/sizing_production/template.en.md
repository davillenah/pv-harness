# Introduction

The purpose of this study is to establish the final sizing of the array and to assess its energy production over its service life: the maximum effective power, the actual Performance Ratio, the expected monthly and annual production, its uncertainty, the degradation over time and the use of the energy in zero-export self-consumption.

The expected production of a photovoltaic system is not a single value: it depends on the irradiation of the year, on temperature, on system losses and on module ageing. For this reason, in addition to the central value (P50), production values with higher probabilities of being exceeded are determined, which are relevant for risk analysis.

In this project the energy produced is useful only if the main load (@@LOAD@@) is consuming at the time of generation, since the system does not export to the grid. The use of the energy therefore depends on the load use profile, which is unknown, and is analysed by scenarios.

The final result of the study is the annual and monthly production, the P50 to P99 values, the evolution of production over 25 years and the energy used in different use scenarios.

# Design data

The input data come from the solar resource, layout, shading, inverter and DC and AC electrical design reports, complemented with the uncertainty and degradation assumptions.

| **Parameter** | **Value** |
|---|---|
| Array power | @@KWP@@ kWp (@@N@@ modules of @@PMAX@@ Wp) |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Annual irradiation on the array plane | @@ANNUAL_PLANE@@ kWh/m² |
| Nominal AC power | @@AC_KW@@ kW (@@INVERTERS@@) |
| DC/AC ratio | @@RATIO@@ |
| Module degradation (design assumption) | @@DEGRADATION_FIRST@@ % in the first year and @@DEGRADATION_ANNUAL@@ % per year from the second |

# General calculation methodology

The production assessment brings together the solar resource, the system performance and the uncertainties of each calculation stage.

## Purpose of the methodology

The methodology determines the expected production and its uncertainty, projects degradation over time and estimates the energy actually used against a variable consumption.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence for final sizing and production](./assets/production_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence for final sizing and production.
:::

Each stage uses earlier results: the monthly production feeds the uncertainty and degradation analyses, and the load use profile determines the usable fraction.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $E$ | Energy produced | kWh |
| $P_{pico}$ | Array peak power | kWp |
| $H_T$ | Irradiation on the array plane | kWh/m² |
| PR | Performance Ratio | - |
| $\sigma$ | Combined uncertainty | % |
| $z$ | Exceedance probability factor | - |
| $D$ | Annual degradation | %/year |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| IEC 61724-1 | Performance assessment of photovoltaic systems |
| Quadratic combination of uncertainties | P50, P75, P90 and P99 values |
| Linear degradation | Production over 25 years |
| Sinusoidal daily profile | Energy used according to load use |

The uncertainty and degradation values are design assumptions and must be checked against measured data and the manufacturer warranty.

## Formulation

### Losses and Performance Ratio

Monthly energy is calculated with the irradiation on the array plane from FV-MC-01 and a monthly Performance Ratio that combines the thermal losses, calculated month by month, with the remaining losses:

$$ E_m = P_{pico} \cdot \bar H_{T,m} \cdot d_m \cdot PR_m \qquad PR_m = (1 - L_{t,m}) \prod_i (1 - L_i) $$

The thermal loss is obtained with the cell temperature $T_c = T_{amb} + @@DAY_RISE@@ + \frac{NOCT - 20}{800} \cdot G_{op}$ and the power coefficient of −@@GAMMA@@ %/°C, with NOCT = @@NOCT@@ °C.

Shading and incidence angle losses come from FV-MC-05; DC and AC conductor losses from FV-MC-07 and FV-MC-08; efficiency and power limit clipping from FV-MC-06. Soiling and mismatch losses are project criteria.

### Uncertainty

The components are combined quadratically:

$$ \sigma = \sqrt{\sigma_{irr}^2 + \sigma_{mod}^2 + \sigma_{perd}^2 + \sigma_{var}^2} \qquad E_{Pxx} = E_{P50}\,(1 - z\,\sigma) $$

| **Component** | **Uncertainty [%]** |
|---|:---:|
| Solar resource (@@DATABASE@@ database) | @@SIG_IRRADIANCE@@ |
| Transposition and module model | @@SIG_MODEL@@ |
| Assumed losses | @@SIG_LOSSES@@ |
| Year-to-year variability | @@SIG_YEAR@@ |
| **Total** | **@@SIGMA@@** |

## Scope of the methodology

This report assesses the energy production of the array and its use. It does not include:

- the economic evaluation (FV-MC-10);
- the sizing of the battery bank;
- detailed hourly simulations;
- the determination of the solar resource.

These analyses are developed in specific complementary reports.

# Calculation

## System losses

@@TABLE_LOSSES@@

@@TABLE_PR@@

![Loss waterfall that determines the annual Performance Ratio](./assets/pr_losses.png){ width=75% }

::: {custom-style="Anexo"}
Figure 2. Loss waterfall that determines the annual Performance Ratio.
:::

## Maximum effective power

In cold and clear conditions (cell at @@COLD_CELL@@ °C and @@PEAK_IRRADIANCE@@ W/m²) the array delivers up to @@PEAK_DC_KW@@ kW DC; with the inverter efficiency and the AC losses, the effective AC power is **@@EFFECTIVE_KW@@ kW**, against the @@AC_KW@@ kW nominal of the inverters. With an instantaneous irradiance @@BOOST_PCT@@ % higher (cloud reflection) the effective power would be @@EFFECTIVE_BOOST_KW@@ kW, @@BOOST_COMMENT@@

## Expected monthly production (P50)

@@TABLE_PRODUCTION@@

The array delivers between @@WORST_DAY_KWH@@ kWh/day (@@WORST_MONTH@@) and @@BEST_DAY_KWH@@ kWh/day (@@BEST_MONTH@@).

![Expected monthly production of the array (P50)](./assets/monthly_production.png){ width=80% }

::: {custom-style="Anexo"}
Figure 3. Expected monthly production of the array (P50).
:::

## Uncertainty

@@TABLE_EXCEEDANCE@@

## Degradation over @@YEARS@@ years

@@TABLE_DEGRADATION@@

The accumulated energy over @@YEARS@@ years is @@ACCUMULATED_KWH@@ kWh, with an average of @@AVERAGE_KWH@@ kWh/year.

![Evolution of annual production due to module degradation](./assets/degradation.png){ width=75% }

::: {custom-style="Anexo"}
Figure 4. Evolution of annual production due to module degradation.
:::

## Sensitivity to the Performance Ratio

@@TABLE_SENSITIVITY@@

## Use in zero-export self-consumption

@@LOAD_COMMENT@@

@@TABLE_WINDOWS@@

@@TABLE_COVERAGE@@

The planned battery bank would recover part of the curtailed energy; sizing it requires knowing the load use profile.

![Annual photovoltaic production against the load demand according to daily hours of use](./assets/load_coverage.png){ width=75% }

::: {custom-style="Anexo"}
Figure 5. Annual photovoltaic production against the load demand according to daily hours of use.
:::

![Energy used according to the daily operating hours of the load](./assets/self_use.png){ width=75% }

::: {custom-style="Anexo"}
Figure 6. Energy used according to the daily operating hours of the load.
:::

> **Note.** The load use profile is unknown. The curve must be adjusted when the actual load curve is available; use concentrated around noon takes almost all the energy generated.

# Results

| **Parameter** | **Value** |
|---|---|
| Maximum effective AC power | @@EFFECTIVE_KW@@ kW |
| Actual Performance Ratio (with clipping) | @@PR@@ |
| Annual production P50 (year 1) | @@E0@@ kWh |
| Specific yield | @@YIELD@@ kWh/kWp·year |
| Capacity factor (AC, @@AC_KW@@ kW) | @@CAPACITY_FACTOR@@ % |
| Annual production P90 | @@P90@@ kWh |
| Production in year @@YEARS@@ | @@LAST_YEAR_KWH@@ kWh |
| Accumulated production over @@YEARS@@ years | @@ACCUMULATED_KWH@@ kWh |
| Month of highest / lowest production | @@BEST_MONTH_TITLE@@ (@@BEST_MONTH_KWH@@ kWh) / @@WORST_MONTH_TITLE@@ (@@WORST_MONTH_KWH@@ kWh) |

![Annual production according to the exceedance probability](./assets/exceedance_probabilities.png){ width=70% }

::: {custom-style="Anexo"}
Figure 7. Annual production according to the exceedance probability.
:::

# Conclusions

The @@KWP@@ kWp array produces @@E0@@ kWh in the first year (P50), with an actual Performance Ratio of @@PR@@ and a specific yield of @@YIELD@@ kWh/kWp·year; the P90 value is @@P90@@ kWh. Monthly production ranges between @@WORST_MONTH_KWH@@ kWh (@@WORST_MONTH@@) and @@BEST_MONTH_KWH@@ kWh (@@BEST_MONTH@@). The energy used depends on the load use profile, which is the data item still needed to close this assessment.

# References

- IEC 61724-1. *Photovoltaic system performance – Monitoring*.
- IEC 61853. *Photovoltaic module performance testing and energy rating*.
- Reports FV-MC-01, FV-MC-03, FV-MC-05, FV-MC-06, FV-MC-07 and FV-MC-08 of this project.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Array power | @@KWP@@ kWp |
| Annual irradiation on the plane | @@ANNUAL_PLANE@@ kWh/m² |
| Performance Ratio | @@PR@@ |
| Annual production P50 | @@E0@@ kWh |
| Combined uncertainty | @@SIGMA@@ % |
| Degradation | @@DEGRADATION_FIRST@@ % in the first year and @@DEGRADATION_ANNUAL@@ % per year from the second |

## Annex B - Graphical evidence

### Production

![Loss waterfall that determines the annual Performance Ratio](./assets/pr_losses.png)

![Expected monthly production of the array (P50)](./assets/monthly_production.png)

![Annual production according to the exceedance probability](./assets/exceedance_probabilities.png)

### Degradation and use

![Evolution of annual production due to module degradation](./assets/degradation.png)

![Energy used according to the daily operating hours of the load](./assets/self_use.png)

![Annual photovoltaic production against the load demand according to daily hours of use](./assets/load_coverage.png)

### Calculation diagrams

![Calculation sequence for final sizing and production](./assets/production_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $E$ | Energy produced | kWh |
| $P_{pico}$ | Peak power | kWp |
| PR | Performance Ratio | - |
| $\sigma$ | Combined uncertainty | % |
| $z$ | Exceedance factor | - |
| $D$ | Annual degradation | %/year |
