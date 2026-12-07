# Introduction

@@CLAUSE_PURPOSE@@

The inverter is the element that converts the direct current of the modules into alternating current usable by the load switchboard. Its power, input voltage range and ability to integrate storage condition the design of the rest of the system, so it is selected once the characteristics of the array are known.

@@CLAUSE_NEEDS@@

@@CLAUSE_RESULT@@

# Design data

The project requirements and the characteristics of the candidate equipment are summarized below.

## Project requirements

| **Requirement** | **Value** |
|---|---|
| Array | @@N@@ modules of @@MODULE_POWER@@ Wp = @@KWP@@ kWp (FV-MC-03-L) |
| Grid connection | @@GRID@@ |
@@CLAUSE_REGIME@@
| Main load | @@LOAD@@ |
@@CLAUSE_SUPPLY@@
| Availability | Obtainable in @@COUNTRY@@ |

## Inverters considered

@@INVERTER_AVAILABILITY@@

@@TABLE_INVERTERS@@

@@INVERTER_COMMON@@

# General calculation methodology

Inverter selection does not depend only on its rated power: it must be verified that the array respects the input limits of the equipment and that power clipping in the hours of highest irradiance is negligible.

## Purpose of the methodology

The methodology compares alternative inverter configurations by the DC to AC power ratio, the maximum photovoltaic input and the annual energy clipping, and adopts the one that best answers the project requirements.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the inverter selection](./assets/inverter_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the inverter selection.
:::

@@CLAUSE_SEQUENCE@@

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$ | Array power at STC | kWp |
| $P_{AC}$ | Rated AC power | kW |
| $r$ | DC/AC ratio | - |
| $G_T$ | Irradiance on the array plane | W/m² |
| $T_c$ | Cell temperature | °C |
| $k_{DC}$ | DC loss factor | - |
| $\eta$ | European efficiency of the inverter | - |
| $\gamma$ | Power temperature coefficient | %/°C |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| DC/AC ratio | Inverter sizing |
| Hourly profile of the mean day | Estimate of power clipping |
| IEC 62109 / IEC 62116 | Inverter safety and anti-islanding protection |
@@CLAUSE_METHOD@@

The hourly profile is obtained with the transposition model of report FV-MC-01 and complemented with a case of instantaneous irradiance @@BOOST_PCT@@ % higher, which represents the effect of cloud reflection.

## Formulation

### DC/AC ratio

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

It is also verified that $P_{DC,STC} \leq P_{DC,max}$ of the inverter, and that the voltage and current of each string meet the input limits, which is verified in the DC design (FV-MC-07).

### Power clipping

The mean hourly profile of each month is estimated with the model of FV-MC-01 (tilt @@TILT@@°, azimuth @@AZIMUTH@@°). The DC power in each hour is

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

with $k_{DC} = @@K_DC@@$ (soiling, mismatch, DC cables and other losses, according to the project criterion) and an inverter efficiency of @@EFFICIENCY@@ %. The AC power is limited to the rated power of the equipment and the input power to its DC maximum. The mean profile does not contain the peaks due to cloud reflection, so a case with instantaneous irradiance @@BOOST_PCT@@ % higher is also presented as a sensitivity on the mean-day profile: it is not an upper bound of the clipping at the peaks.

## Scope of the methodology

@@CLAUSE_SCOPE@@

@@CLAUSE_SCOPE_STORAGE@@
- the DC and AC design;
- the string configuration;
- the economic evaluation.

These analyses are developed in specific complementary reports.

# Calculation

## Comparison of configurations

@@TABLE_CONFIGURATIONS@@

@@LIST_CONFIGURATIONS@@

![Comparison between the inverter configurations analysed](./assets/configuration_comparison.png){ width=75% }

::: {custom-style="Anexo"}
Figure 2. Comparison between the inverter configurations analysed.
:::

## Sensitivity to the DC/AC ratio

The table evaluates the adopted inverter model with the number of units that brings the DC/AC ratio closest to each target, using the same hourly profiles of the mean day of each month, multiplied by the days of the month, as the clipping of the comparison. The adopted configuration is marked. A whole number of inverters cannot reach every target ratio, so targets that lead to the same number of units share a row.

@@TABLE_SENSITIVITY@@

The annual clipping loss comes from mean-day profiles, which do not contain the peaks of irradiance: it underestimates the clipping at the peaks and must not be read as the peak loss.

## Adopted configuration

@@ADOPTED_SENTENCE@@

| **Parameter** | **Value** |
|---|---|
| Strings per inverter (modules in series) | @@PLAN@@ |
| DC/AC ratio | @@RATIO@@ |
| Rated AC current, total | @@IAC_NOM@@ A (max. @@IAC_MAX@@ A) |
| Maximum PV input power | @@UNIT_PDC_MAX@@ kW per inverter, used at @@DC_USE_PCT@@ % |
| DC power when cold and clear | @@COLD_DC@@ kW per inverter (at @@COLD_CELL@@ °C and @@PEAK_IRRADIANCE@@ W/m², without losses), @@COLD_RELATION@@ @@UNIT_PDC_MAX@@ kW |

@@COLD_COMMENT@@

@@PEAK_CONDITION@@

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figure 3. Mean-day DC power in December and June against the inverter capacity.
:::

@@PEAK_COMMENT@@

> **Note.** The curves correspond to the mean day of each month according to the model of the methodology; they do not represent instantaneous peaks due to cloud reflection.

@@CLAUSE_FLOW_SECTION@@

# Results

| **Parameter** | **Value** |
|---|---|
| Inverters | @@ADOPTED_INVERTERS@@ |
| AC power | @@AC_POWER@@ kW rated (@@AC_POWER_MAX@@ kW maximum) |
| DC/AC ratio | @@RATIO@@ |
| Annual energy clipping | @@CLIPPING@@ % (mean profile); @@CLIPPING_BOOST@@ % (with irradiance +@@BOOST_PCT@@ %)@@BOOST_CAVEAT@@ |
| Total rated AC current | @@IAC_NOM@@ A |
@@CLAUSE_DATA_ROWS@@

## Minimum technical specification of the inverter

| **Feature** | **Requirement** |
|---|---|
@@CLAUSE_SPEC_TYPE@@
| Total rated AC power | @@SPEC_POWER@@ |
| Output voltage | @@GRID_SPEC@@ |
| DC inputs | @@SPEC_DC_INPUTS@@ |
| European efficiency | ≥ @@SPEC_EFFICIENCY@@ % |
@@CLAUSE_SPEC_FLOW@@
| Protections | Anti-islanding, reverse polarity, insulation, residual current, type II DC surge |
| Standards | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC according to IEC 61000-6 |
| Ingress protection | IP65 or higher |
| Availability | Representative or technical service in @@COUNTRY@@ |

# Conclusions

@@CONCLUSION@@

@@CLAUSE_CONCLUSION@@

# References

- IEC 62109-1 / 62109-2. *Safety of power converters for use in photovoltaic power systems*.
- IEC 62116. *Utility-interconnected photovoltaic inverters – Test procedure of islanding prevention measures*.
@@CLAUSE_GRID_STANDARD@@
- Datasheets of the inverters @@INVERTER_BRANDS@@ @@INVERTER_MODELS@@.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Array | @@N@@ modules of @@MODULE_POWER@@ Wp (@@KWP@@ kWp) |
| Grid | @@GRID_SHORT@@ |
@@CLAUSE_ANNEX_REGIME@@
| Load | @@LOAD_SHORT@@ |
@@CLAUSE_ANNEX_TYPE@@
| Adopted configuration | @@UNITS_SHORT@@ (@@AC_POWER@@ kW) |
| DC/AC ratio | @@RATIO@@ |
@@CLAUSE_ANNEX_BATTERY@@

## Annex B - Graphical evidence

### Comparison and operation

![Comparison between the inverter configurations analysed](./assets/configuration_comparison.png)

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png)

@@CLAUSE_FIGURE@@

### Calculation diagrams

![Calculation sequence of the inverter selection](./assets/inverter_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$ | Array power at STC | kWp |
| $P_{AC}$ | Rated AC power | kW |
| $r$ | DC/AC ratio | - |
| $G_T$ | Irradiance on the plane | W/m² |
| $T_c$ | Cell temperature | °C |
| $k_{DC}$ | DC loss factor | - |
