<!--
Energy production and yield assessment report. It replaces the reports of energy production, of the plane losses by incidence and
obstacles, and of shade between rows, which are its parts. The template holds no project data, only markers. The
aspects of the model whose method the harness does not have yet are filled by an OPEN_... marker, which declares them
open (backlog CHG-212).
-->

# Introduction

## Purpose

@@CLAUSE_PURPOSE@@

The report sets the methodology, the solar parameters and the results of the energy simulation of the plant: the energy expected at the connection point, the specific yield, the performance index (Performance Ratio) according to IEC 61724-1, its uncertainty and the evolution of production over the service life.

The expected production of a photovoltaic system is not a single value: it depends on the irradiation of the year, on temperature, on system losses and on module ageing. For this reason, in addition to the central value (P50), production values with higher probabilities of being exceeded are determined, which are relevant for risk analysis.

@@CLAUSE_CONTEXT@@

## Scope

The report covers the loss chain from the irradiation on the array plane to the energy at the connection point, including the losses of the plane (incidence angle and obstacles) and the shade between rows. It does not include:

- the economic evaluation;
@@CLAUSE_STORAGE@@
- detailed hourly simulations;
- the determination of the solar resource, which is developed in the solar resource report (PV-CR-01).

# Reference standards and tools

| **Reference** | **Application** |
|---|---|
| IEC 61724-1 | Photovoltaic system performance: indicators $Y_r$, $Y_f$ and $PR$ |
| IEC 61853-1 / IEC 61853-2 | Photovoltaic module performance and energy rating |
| Calculation model | Photovoltaic engineering harness: monthly Performance Ratio model with month-by-month thermal loss, checked against pvlib |
| Meteorological database | @@DATABASE@@, monthly means published by the solar resource report (PV-CR-01) |

# Design data

The input data come from the solar resource, layout and integrated electrical design reports, complemented with the loss, uncertainty and degradation assumptions of the project.

## Site and solar resource

### Project location

| **Parameter** | **Value** | **Unit** |
|---|---|---|
| Latitude | @@MEMO_LATITUDE@@ | ° |
| Longitude | @@MEMO_LONGITUDE@@ | ° |
| Ground albedo | @@MEMO_ALBEDO@@ | - |

### Monthly solar resource and ambient temperature

Monthly mean values of the selected database, as published by the solar resource report:

@@MEMO_RESOURCE_TABLE@@

@@OPEN_WIND@@

![Monthly solar resource and ambient temperature](./assets/monthly_resource.png){ width=85% }

::: {custom-style="Anexo"}
Figure 1. Monthly solar resource and ambient temperature.
:::

## System configuration

| **Parameter** | **Value** |
|---|---|
| Array power ($P_{STC}$) | @@KWP@@ kWp (@@N@@ modules of @@PMAX@@ Wp) |
| Nominal AC power | @@AC_KW@@ kW (@@INVERTERS@@) |
| DC/AC ratio | @@RATIO@@ |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Row pitch | @@ROW_PITCH@@ m |
| Annual irradiation on the array plane | @@ANNUAL_PLANE@@ kWh/m² |
| Module degradation (design assumption) | @@DEGRADATION_FIRST@@ % in the first year and @@DEGRADATION_ANNUAL@@ % per year from the second |

@@OPEN_BIFACIAL@@

# General calculation methodology

The production assessment brings together the solar resource, the system performance and the uncertainties of each calculation stage.

## Purpose of the methodology

The methodology determines the expected production and its uncertainty, projects degradation over time and estimates the energy actually used against a variable consumption.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence for energy production](./assets/production_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Calculation sequence for energy production.
:::

Each stage uses earlier results: the plane losses and the shade between rows enter the loss chain, the monthly production feeds the uncertainty and degradation analyses, and the load use profile determines the usable fraction.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $E$ | Energy produced | kWh |
| $P_{STC}$ | Array power at STC | kWp |
| $H_{POA}$, $\bar H_T$ | Irradiation on the array plane (monthly, daily mean) | kWh/m² |
| $Y_r$ | Reference yield | kWh/kWp |
| $Y_f$ | Final yield | kWh/kWp |
| PR | Performance Ratio | - |
| $\theta$ | Angle of incidence | ° |
| $b_0$ | Coefficient of the incidence model | - |
| $\sigma$ | Combined uncertainty | % |
| $z$ | Exceedance probability factor | - |
| $D$ | Annual degradation | %/year |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| IEC 61724-1 | Performance indicators |
| ASHRAE incidence model | Incidence angle loss |
| Sun profile angle over parallel rows | Shade between rows |
| Quadratic combination of uncertainties | Declared exceedance levels (P50, P75, P90) |
| Linear degradation | Production over @@YEARS@@ years |
| Sinusoidal daily profile | Energy used according to load use |

The uncertainty and degradation values are design assumptions and must be checked against measured data and the manufacturer warranty.

## Formulation

### Performance indicators (IEC 61724-1)

$$ Y_r = \frac{H_{POA}}{G_{STC}} \qquad Y_f = \frac{E}{P_{STC}} \qquad PR = \frac{Y_f}{Y_r} = \frac{E}{P_{STC} \cdot H_{POA} / G_{STC}} $$

with $G_{STC}$ = 1 kW/m², so that $Y_r$ in kWh/kWp equals the plane irradiation in kWh/m².

### Losses and Performance Ratio

Monthly energy is calculated with the irradiation on the array plane and a monthly Performance Ratio that combines the thermal losses, calculated month by month, with the remaining losses, multiplicatively:

$$ E_m = P_{STC} \cdot \bar H_{T,m} \cdot d_m \cdot PR_m \qquad PR_m = (1 - L_{t,m}) \prod_i (1 - L_i) $$

The thermal loss is obtained with the cell temperature $T_c = T_{amb} + @@DAY_RISE@@ + \frac{NMOT - 20}{800} \cdot G_{op}$ and the power coefficient of −@@GAMMA@@ %/°C, with NMOT = @@NOCT@@ °C. It is the NMOT model of the solar-resource memo; here it is applied to the mean day of each month, weighted by the irradiance of every hour, with a rise of @@DAY_RISE@@ °C declared for the mean day, and there to the extreme design condition with the mounting rise of the design basis.

Shading and incidence angle losses come @@MEMO_LOSS_SOURCE@@; DC and AC conductor losses from PV-CR-02 (parts I and II); efficiency and power limit clipping from PV-CR-02 (equipment selection). Soiling and mismatch losses are project criteria.

### Angle of incidence

The ASHRAE model is applied to the direct radiation of each hour of the mean day of each month, and the loss is referred to the total irradiation on the plane:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

### Shade between rows

Long parallel rows on a horizontal surface are considered, with one module in depth. For the mean day of each month the inclined part of a row shaded by the previous one is calculated hour by hour from the sun profile angle, and the direct radiation of that part is deducted. The first row receives no shade.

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

### Degradation

$$ E(n) = E_0 \left[1 - d_1 - d_{annual}\,(n - 1)\right] $$

where $E_0$ is the P50 production before degradation, $d_1$ the degradation of the first year and $d_{annual}$ that of each following year.

# Calculation

## System loss model

The energy delivered results from applying, in cascade, the loss factors from the irradiation on the array plane to the connection point.

### Transposition to the array plane

The annual irradiation on the array plane differs from the horizontal one by **@@MEMO_TRANSPOSITION_GAIN@@ %**, according to the adopted tilt and azimuth and the transposition model of the solar resource report.

### Part I. Angle of incidence and obstacles

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@INC_TILT@@° / @@INC_AZIMUTH@@° (North towards East) |
| Coefficient $b_0$ | @@INC_B0@@ |
| Incidence angle loss | @@INC_INCIDENCE_LOSS@@ % |

@@INC_OBSTACLES@@

### Part II. Shade between rows

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@ROW_TILT@@° / @@ROW_AZIMUTH@@° (North towards East) |
| Rows | @@ROW_ROWS@@ |
| Row pitch | @@ROW_PITCH@@ m |
| Projected depth of a row | @@ROW_DEPTH@@ m |
| Inclined length of a row | @@ROW_SLOPE@@ m |

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Monthly loss by shade between rows](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figure 3. Monthly loss by shade between rows.
:::

The calculation is geometric. It does not include the electrical effect of partial shade, the diffuse radiation hidden by the rows, sloping ground or obstacles of the surroundings.

### Part III. System losses and Performance Ratio

@@TABLE_LOSSES@@

@@INVERTER_CURVE@@

@@TABLE_PR@@

![Loss waterfall that determines the annual Performance Ratio](./assets/pr_losses.png){ width=75% }

::: {custom-style="Anexo"}
Figure 4. Loss waterfall that determines the annual Performance Ratio.
:::

### Other module and operation losses

- **Low irradiance.** @@OPEN_LOW_LIGHT@@
- **Light induced degradation and module quality.** @@OPEN_LID_QUALITY@@
- **Unavailability and auxiliary consumption.** @@OPEN_AVAILABILITY@@

## Maximum effective power

In cold and clear conditions (cell at @@COLD_CELL@@ °C and @@PEAK_IRRADIANCE@@ W/m²) the array delivers up to @@PEAK_DC_KW@@ kW DC; with the inverter efficiency and the AC losses, the effective AC power is **@@EFFECTIVE_KW@@ kW**, against the @@AC_KW@@ kW nominal of the inverters. With an instantaneous irradiance @@BOOST_PCT@@ % higher (cloud reflection) the effective power would be @@EFFECTIVE_BOOST_KW@@ kW, @@BOOST_COMMENT@@

## Energy production of year 1

### Monthly energy balance (P50)

@@TABLE_PRODUCTION@@

The array delivers between @@WORST_DAY_KWH@@ kWh/day (@@WORST_MONTH@@) and @@BEST_DAY_KWH@@ kWh/day (@@BEST_MONTH@@).@@CURTAILMENT@@

This production follows from the monthly Performance Ratio model with each loss listed above. The annual energy of the equipment selection (PV-CR-02) comes from hourly profiles of the mean day with one DC factor, only to compare inverter configurations: the two figures rest on different bases and are not expected to coincide.

![Expected monthly production of the array (P50)](./assets/monthly_production.png){ width=80% }

::: {custom-style="Anexo"}
Figure 5. Expected monthly production of the array (P50).
:::

### Performance indicators (IEC 61724-1)

@@MEMO_INDICATOR_TABLE@@

Over the year, the reference yield is $Y_r$ = @@MEMO_YR@@ kWh/kWp, the final yield $Y_f$ = @@MEMO_YF@@ kWh/kWp and the Performance Ratio $PR$ = @@MEMO_PR_IEC@@ %.

@@OPEN_DC_ENERGY@@

![Reference and final yields and monthly Performance Ratio](./assets/performance_indicators.png){ width=85% }

::: {custom-style="Anexo"}
Figure 6. Reference and final yields and monthly Performance Ratio.
:::

### Uncertainty and probabilistic scenarios

@@TABLE_EXCEEDANCE@@

![Annual production according to the exceedance probability](./assets/exceedance_probabilities.png){ width=70% }

::: {custom-style="Anexo"}
Figure 7. Annual production according to the exceedance probability.
:::

## Degradation and production over @@YEARS@@ years

@@TABLE_DEGRADATION@@

@@DEGRADATION_NOTE@@

The accumulated energy over @@YEARS@@ years is @@ACCUMULATED_KWH@@ kWh, with an average of @@AVERAGE_KWH@@ kWh/year.

![Evolution of annual production due to module degradation](./assets/degradation.png){ width=75% }

::: {custom-style="Anexo"}
Figure 8. Evolution of annual production due to module degradation.
:::

@@OPEN_CO2@@

## Sensitivity to the Performance Ratio

@@TABLE_SENSITIVITY@@

@@CLAUSE_TITLE@@

@@LOAD_COMMENT@@

@@TABLE_WINDOWS@@

@@TABLE_COVERAGE@@

@@LOAD_BALANCE@@

@@CLAUSE_NOTE@@

![Annual photovoltaic production against the load demand according to daily hours of use](./assets/load_coverage.png){ width=75% }

::: {custom-style="Anexo"}
Figure 9. Annual photovoltaic production against the load demand according to daily hours of use.
:::

![Energy used according to the daily operating hours of the load](./assets/self_use.png){ width=75% }

::: {custom-style="Anexo"}
Figure 10. Energy used according to the daily operating hours of the load.
:::

> **Note.** The use profile of the load is unknown. The curve must be adjusted when the real load curve is available; a use concentrated around noon takes almost all the energy generated.

# Results

| **Parameter** | **Value** |
|---|---|
| Maximum effective AC power | @@EFFECTIVE_KW@@ kW |
| Real Performance Ratio (with clipping) | @@PR@@ |
| Annual production P50 (before degradation) | @@E0@@ kWh |
| Specific yield ($Y_f$) | @@YIELD@@ kWh/kWp·year |
| Capacity factor (AC, @@AC_KW@@ kW) | @@CAPACITY_FACTOR@@ % |
| Annual production P90 | @@P90@@ kWh |
| Production in year @@YEARS@@ | @@LAST_YEAR_KWH@@ kWh |
| Accumulated production over @@YEARS@@ years | @@ACCUMULATED_KWH@@ kWh |
| Month of highest / lowest production | @@BEST_MONTH_TITLE@@ (@@BEST_MONTH_KWH@@ kWh) / @@WORST_MONTH_TITLE@@ (@@WORST_MONTH_KWH@@ kWh) |
| Incidence angle loss | @@INC_INCIDENCE_LOSS@@ % |
| Loss by shade between rows | @@ROW_ANNUAL_LOSS@@ % |

# Conclusions

1. **Expected performance.** The @@KWP@@ kWp array produces @@E0@@ kWh per year before module degradation (P50), with a real Performance Ratio of @@PR@@ and a specific yield of @@YIELD@@ kWh/kWp·year; the P90 value is @@P90@@ kWh. Monthly production ranges between @@WORST_MONTH_KWH@@ kWh (@@WORST_MONTH@@) and @@BEST_MONTH_KWH@@ kWh (@@BEST_MONTH@@).
2. **Plane and row losses.** The annual incidence angle loss is @@INC_INCIDENCE_LOSS@@ %. @@INC_OBSTACLES@@ @@ROW_CONCLUSION@@
3. **Use of the energy.** The energy used depends on the use profile of the load, which is the pending input to close this assessment.
4. **Cleaning.** The cleaning plan of the modules must keep the soiling loss adopted in the loss chain; the washing frequency is not calculated in this report.
5. **Check at commissioning.** The Performance Ratio is verified according to IEC 61724-1 with a calibrated pyranometer on the array plane and the back-of-module temperature, and compared with the value of this report.
6. **Open aspects.** @@MEMO_OPEN_SUMMARY@@

# References

- IEC 61724-1. *Photovoltaic system performance – Monitoring*.
- IEC 61853. *Photovoltaic module performance testing and energy rating*.
- ASHRAE. Incidence angle modifier model.
- Reports PV-CR-01, PV-CR-01 and PV-CR-02 of this project.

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

### Resource and performance

![Monthly solar resource and ambient temperature](./assets/monthly_resource.png)

![Reference and final yields and monthly Performance Ratio](./assets/performance_indicators.png)

### Losses

![Monthly loss by shade between rows](./assets/row_shading_loss.png)

![Loss waterfall that determines the annual Performance Ratio](./assets/pr_losses.png)

### Production

![Expected monthly production of the array (P50)](./assets/monthly_production.png)

![Annual production according to the exceedance probability](./assets/exceedance_probabilities.png)

### Degradation and use

![Evolution of annual production due to module degradation](./assets/degradation.png)

![Energy used according to the daily operating hours of the load](./assets/self_use.png)

![Annual photovoltaic production against the load demand according to daily hours of use](./assets/load_coverage.png)

### Calculation diagrams

![Calculation sequence for energy production](./assets/production_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $E$ | Energy produced | kWh |
| $P_{STC}$ | Peak power | kWp |
| $Y_r$, $Y_f$ | Reference and final yields | kWh/kWp |
| PR | Performance Ratio | - |
| $\sigma$ | Combined uncertainty | % |
| $z$ | Exceedance factor | - |
| $D$ | Annual degradation | %/year |
