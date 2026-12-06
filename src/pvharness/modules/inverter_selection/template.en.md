# Introduction

The purpose of this study is to define the inverter of the photovoltaic system: to compare the possible configurations with equipment available in the market of @@COUNTRY@@, verify their compatibility with the array and establish the criteria for operation without export to the grid and for the future addition of a battery bank.

The inverter is the element that converts the direct current of the modules into alternating current usable by the load switchboard. Its power, input voltage range and ability to integrate storage condition the design of the rest of the system, so it is selected once the characteristics of the array are known.

Two project requirements guide the selection: the system must not export energy to the utility grid and it must be ready to add batteries in the future. Both favour @@PHASE_PLURAL@@ high-voltage hybrid inverters, which can control the exchange with the grid and accept batteries without replacing the equipment.

The final result of the study is the inverter selection, the DC to AC power ratio, the estimate of power clipping and the criteria for zero export and storage readiness.

# Design data

The project requirements and the characteristics of the candidate equipment are summarized below.

## Project requirements

| **Requirement** | **Value** |
|---|---|
| Array | @@N@@ modules of @@MODULE_POWER@@ Wp = @@KWP@@ kWp (FV-MC-03) |
| Grid connection | @@GRID@@ |
| Operating regime | Self-consumption, no export to the grid |
| Main load | @@LOAD@@ |
| Switchboard supply | Two sources: photovoltaic array and utility |
| Storage | Not at this stage; system ready for a future battery bank |
| Inverter type | Hybrid (accepts batteries without replacing the equipment) |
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

Each stage depends on the previous ones: the requirements define the candidates, these are compared by DC/AC ratio and clipping, and the adopted configuration determines how zero export and battery readiness are implemented.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$ | Array power at STC | kWp |
| $P_{AC}$ | Rated AC power | kW |
| $r$ | DC/AC ratio | - |
| $G_T$ | Irradiance on the array plane | kW/m² |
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
| Metering with current transformers | Zero export control |

The hourly profile is obtained with the transposition model of report FV-MC-01 and complemented with a case of instantaneous irradiance @@BOOST_PCT@@ % higher, which represents the effect of cloud reflection.

## Formulation

### DC/AC ratio

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

It is also verified that $P_{DC,STC} \leq P_{DC,max}$ of the inverter, and that the voltage and current of each string meet the input limits, which is verified in the DC design (FV-MC-07).

### Power clipping

The mean hourly profile of each month is estimated with the model of FV-MC-01 (tilt @@TILT@@°, azimuth @@AZIMUTH@@°). The DC power in each hour is

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

with $k_{DC} = @@K_DC@@$ (soiling, mismatch, DC cables and other losses, according to the project criterion) and an inverter efficiency of @@EFFICIENCY@@ %. The AC power is limited to the rated power of the equipment and the input power to its DC maximum. The mean profile does not contain the peaks due to cloud reflection, so a case with instantaneous irradiance @@BOOST_PCT@@ % higher is also presented as an upper bound of clipping.

## Scope of the methodology

This report determines the type and number of inverters and defines the conditions for operation without export and for battery readiness. It does not include:

- the sizing of the battery bank;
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

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figure 3. Mean-day DC power in December and June against the inverter capacity.
:::

@@PEAK_COMMENT@@

> **Note.** The curves correspond to the mean day of each month according to the model of the methodology; they do not represent instantaneous peaks due to cloud reflection.

## Operation without export

The array must not export energy to the utility grid. The scheme is the following:

1. A @@PHASE_ADJ@@ meter with current transformers (CT) is installed at the utility service entrance, upstream of the inverter connection point, measuring the net power exchanged with the grid.
2. The inverters, set to zero export mode, reduce their production when the imported power tends to zero, so that the power generated never exceeds the instantaneous demand of the switchboard.
3. @@LOAD_BALANCE@@
4. As a backup protection independent of the inverter, a reverse power relay (function 32) is recommended to disconnect the inverters if a flow towards the grid is detected.
5. The CTs must be of a suitable accuracy class and sized for the current of the switchboard service entrance; ratio and direction are verified at commissioning.

The manufacturer must confirm in writing the export limitation mode, the response time and the metering accuracy for the equipment supplied. The utility must also be asked about the requirements that apply to an installation without export connected to its grid.

## Readiness for the battery bank

The selected inverters accept high-voltage batteries (@@BATTERY_RANGE@@ V) on @@BATTERY_INPUTS@@ inputs per unit, with @@BATTERY_CURRENTS@@ A of charge and discharge. So that the future addition requires no equipment replacement or changes to the installation, the following is provided:

- physical space for the battery cabinet or rack next to the inverters, with ventilation and access;
- DC conduits and trays for the battery cabling, and a communications provision (CAN/RS485) towards the inverters;
- power and space reserve in the AC switchboard for the associated protections;
- in the equipment supplied, firmware and battery inputs enabled, and confirmed compatibility with the battery brand chosen (the manufacturer publishes a list of approved batteries);
- the sizing of the battery bank (capacity and power) will be covered by a specific report, once the load use profile is known.

@@BATTERY_LIMIT@@

![Functional diagram of the hybrid inverter with the array, the grid and the planned battery input](./assets/hybrid_scheme.png){ width=85% }

::: {custom-style="Anexo"}
Figure 4. Functional diagram of the hybrid inverter with the array, the grid and the planned battery input.
:::

# Results

| **Parameter** | **Value** |
|---|---|
| Inverters | @@ADOPTED_INVERTERS@@ |
| AC power | @@AC_POWER@@ kW rated (@@AC_POWER_MAX@@ kW maximum) |
| DC/AC ratio | @@RATIO@@ |
| Annual energy clipping | @@CLIPPING@@ % (mean profile); @@CLIPPING_BOOST@@ % (with irradiance +@@BOOST_PCT@@ %) |
| Total rated AC current | @@IAC_NOM@@ A |
| Export to the grid | Zero (meter with CT and reverse power relay) |
| Storage | Ready for a high-voltage battery bank |

## Minimum technical specification of the inverter

| **Feature** | **Requirement** |
|---|---|
| Type | @@PHASE_TYPE@@ hybrid, with high-voltage battery input |
| Total rated AC power | @@SPEC_POWER@@ |
| Output voltage | @@GRID_SPEC@@ |
| DC inputs | @@SPEC_DC_INPUTS@@ |
| European efficiency | ≥ @@SPEC_EFFICIENCY@@ % |
| Zero export | Export limitation function with CT, response ≤ @@SPEC_EXPORT_RESPONSE@@ s |
| Storage | Battery inputs of @@SPEC_BATTERY_RANGE@@ V, with CAN/RS485 communication |
| Protections | Anti-islanding, reverse polarity, insulation, residual current, type II DC surge |
| Standards | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC according to IEC 61000-6 |
| Ingress protection | IP65 or higher |
| Availability | Representative or technical service in @@COUNTRY@@ |

# Conclusions

@@CONCLUSION@@

Operation without export is solved with a meter with CT at the service entrance and a backup reverse power relay. The system is ready to add high-voltage batteries without replacing equipment.

Pending: confirm with the manufacturer the zero export mode and the approval of the equipment in @@COUNTRY@@; ask the utility about the requirements for installations without export; and define the load use profile to size the battery bank.

# References

- IEC 62109-1 / 62109-2. *Safety of power converters for use in photovoltaic power systems*.
- IEC 62116. *Utility-interconnected photovoltaic inverters – Test procedure of islanding prevention measures*.
- AEA 90364-7-712. *Electrical installations in buildings – Solar photovoltaic power supply systems*.
- Datasheets of the inverters @@INVERTER_BRANDS@@ @@INVERTER_MODELS@@.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Array | @@N@@ modules of @@MODULE_POWER@@ Wp (@@KWP@@ kWp) |
| Grid | @@GRID_SHORT@@ |
| Operating regime | Self-consumption without export |
| Load | @@LOAD_SHORT@@ |
| Inverter type | @@PHASE_TYPE@@ high-voltage hybrid |
| Adopted configuration | @@UNITS_SHORT@@ (@@AC_POWER@@ kW) |
| DC/AC ratio | @@RATIO@@ |
| Battery inputs | @@BATTERY_INPUTS@@ per inverter, @@SPEC_BATTERY_RANGE@@ V |

## Annex B - Graphical evidence

### Comparison and operation

![Comparison between the inverter configurations analysed](./assets/configuration_comparison.png)

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png)

### Functional diagram

![Functional diagram of the hybrid inverter with the array, the grid and the planned battery input](./assets/hybrid_scheme.png)

### Calculation diagrams

![Calculation sequence of the inverter selection](./assets/inverter_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$ | Array power at STC | kWp |
| $P_{AC}$ | Rated AC power | kW |
| $r$ | DC/AC ratio | - |
| $G_T$ | Irradiance on the plane | kW/m² |
| $T_c$ | Cell temperature | °C |
| $k_{DC}$ | DC loss factor | - |
