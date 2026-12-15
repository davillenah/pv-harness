<!--
Report PV-CR-02: integrated electrical design (DC + AC) and equipment selection. A document written with the
markers of the integrated electrical design, of the module selection (MS_) and of the physical fit of the modules (MF_).
The template holds no project data, only markers.
-->

# Purpose and scope

## Purpose

@@CLAUSE_ED_PURPOSE@@

The report sets the equipment selection criteria, the design methodology and the results of the integrated electrical verification of the system, and gathers in a single document:

1. the technical comparison of the candidate modules and inverters, with the justification of the selection;
2. the series-parallel configuration of the modules (strings) and its thermal verification against the MPPT trackers;
3. the sizing of the direct current conductors and protections;
4. the coupling of the inverter (DC/AC ratio) and the evacuation circuit and its alternating current protections up to the connection switchboard;
5. the verification of the short-circuit currents, the breaking capacity and the selectivity of the protections;
6. the sizing of the raceways;
7. the earthing, the protection against indirect contact and the protection against lightning;
8. the communications architecture, the metering and the export control.

@@CLAUSE_INV_NEEDS@@

@@CLAUSE_AC_BOARD@@

@@CLAUSE_ED_RESULT@@

## Scope

The report covers the electrical system from the modules to the connection point with the existing switchboard. It does not include:

- the main load (@@AC_LOAD@@) nor the metering equipment and service line of the utility, except the current transformers at the service entrance that measure the exchange, which are sized here;
@@CLAUSE_INV_SCOPE_STORAGE@@
- the structural verification of the cable fixing;
- the energy production and the economic evaluation.

These analyses are developed in specific complementary reports.

# Standards and associated electrical drawings

| **Standard** | **Application** |
|---|---|
@@CLAUSE_ED_STANDARDS@@

# Input data

The starting data come from the adopted module (PV-CR-02), its layout on the structure (PV-CR-01), the design conditions of the site and the candidate equipment.

## Design basis and ambient conditions

| **Parameter** | **Symbol** | **Value** | **Unit** |
|---|---|---|---|
| Minimum design ambient temperature | $T_{amb,min}$ | @@DC_T_MIN@@ | °C |
| Maximum design ambient temperature | $T_{amb,max}$ | @@DC_T_MAX@@ | °C |
| Maximum cell temperature | $T_{c,max}$ | @@DC_T_CELL@@ | °C |
| Reference temperature (STC, 1000 W/m², AM 1.5) | $T_{STC}$ | 25 | °C |

## Project requirements

| **Requirement** | **Value** |
|---|---|
| Array | @@INV_N@@ modules of @@INV_MODULE_POWER@@ Wp = @@INV_KWP@@ kWp |
| Grid connection | @@INV_GRID@@ |
@@CLAUSE_INV_REGIME@@
| Main load | @@INV_LOAD@@ |
@@CLAUSE_INV_SUPPLY@@
| Earthing arrangement | @@PE_EARTHING@@ |
| Equipment availability | Obtainable in @@INV_COUNTRY@@ |

## AC installation and protection of people

| **Parameter** | **Value** |
|---|---|
| System | @@AC_GRID@@ |
| Feeder length from each inverter to the switchboard (max.) | @@AC_L@@ m |
| Conductor | @@AC_CONDUCTOR@@ |
| Resistance at @@AC_R_TEMP@@ °C | @@AC_RESISTANCE@@ Ω/km |
| Rated residual operating current | @@PE_RCD_MA@@ mA |
| Conventional touch voltage limit | @@PE_TOUCH_V@@ V |

# Equipment selection

## Evaluation and selection of the main equipment

### Candidate photovoltaic modules

@@MS_DATA@@

@@MF_DEVELOPMENT@@

@@MF_RESULTS@@

@@MS_DEVELOPMENT@@

@@MS_RESULTS@@

@@MS_CONCLUSIONS@@

### Candidate inverters

@@INV_INVERTER_AVAILABILITY@@

@@INV_TABLE_INVERTERS@@

@@INV_INVERTER_COMMON@@

### Comparison of configurations

@@INV_TABLE_CONFIGURATIONS@@

@@INV_LIST_CONFIGURATIONS@@

![Comparison between the inverter configurations analysed](./assets/configuration_comparison.png){ width=75% }

::: {custom-style="Anexo"}
Figure 4. Comparison between the inverter configurations analysed.
:::

### Sensitivity to the DC/AC ratio

The table evaluates the adopted inverter model with the number of units that brings the DC/AC ratio closest to each target, using the same hourly profiles of the mean day of each month as the clipping of the comparison. The adopted configuration is marked; targets that lead to the same number of units share a row.

@@INV_TABLE_SENSITIVITY@@

The maximum DC/AC ratio allowed is @@INV_MAX_DC_AC@@; origin: @@INV_MAX_DC_AC_SOURCE@@.

The annual clipping loss comes from mean-day profiles, which do not contain the peaks of irradiance: it underestimates the clipping at the peaks and must not be read as the peak loss.

### Justification of the inverter selection

@@INV_ADOPTED_SENTENCE@@

@@CLAUSE_INV_FLOW_SECTION@@

### Minimum technical specification of the inverter

| **Feature** | **Requirement** |
|---|---|
@@CLAUSE_INV_SPEC_TYPE@@
| Total rated AC power | @@INV_SPEC_POWER@@ |
| Output voltage | @@INV_GRID_SPEC@@ |
| DC inputs | @@INV_SPEC_DC_INPUTS@@ |
| European efficiency | ≥ @@INV_SPEC_EFFICIENCY@@ % |
@@CLAUSE_INV_SPEC_FLOW@@
| Protections | Anti-islanding, reverse polarity, insulation, residual current, type II DC surge |
| Standards | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC according to IEC 61000-6 |
| Ingress protection | IP65 or higher |
| Availability | Representative or technical service in @@INV_COUNTRY@@ |

## Consolidated data of the selected equipment

### Selected module: @@DC_MODULE_NAME@@

| **Parameter** | **Symbol** | **Value** | **Unit** |
|---|---|---|---|
| Maximum rated power (STC) | $P_{mpp}$ | @@DC_PMAX@@ | Wp |
| Open-circuit voltage | $V_{oc}$ | @@DC_VOC@@ | V |
| Maximum power point voltage | $V_{mpp}$ | @@DC_VMP@@ | V |
| Short-circuit current | $I_{sc}$ | @@DC_ISC@@ | A |
| Maximum power point current | $I_{mpp}$ | @@DC_IMP@@ | A |
| Temperature coefficient of $V_{oc}$ | $\gamma_{V_{oc}}$ | @@DC_G_VOC@@ | %/°C |
| Temperature coefficient of $P_{mpp}$ | $\gamma$ | @@DC_G_PMAX@@ | %/°C |
| Maximum series fuse | - | @@DC_FUSE@@ | A |
| Maximum system voltage | - | @@DC_SYSTEM_V@@ | V DC |

### Selected inverter

@@DC_INVERTER_SENTENCE@@

| **Parameter** | **Symbol** | **Value** | **Unit** |
|---|---|---|---|
| Maximum input voltage | $V_{dc,max}$ | @@DC_VDC_MAX@@ | V |
| MPPT range | $V_{MPPT}$ | @@DC_MPPT_LOW@@–@@DC_MPPT_HIGH@@ | V |
| Full-load voltage range | $V_{MPPT,full\ load}$ | @@DC_VFULL@@–@@DC_MPPT_HIGH@@ | V |
| MPPT / strings per MPPT | $N_{MPPT}$ | @@DC_MPPT_COUNT@@ / @@DC_STRINGS_PER_MPPT@@ | u |
| Maximum current per MPPT / maximum Isc | $I_{MPPT,max}$ / $I_{sc,MPPT}$ | @@DC_INV_I_MPPT@@ / @@DC_INV_ISC_MPPT@@ | A |
| Maximum PV input power | $P_{DC,max}$ | @@DC_INV_PDC_MAX@@ | kW |
| Rated AC power | $P_{AC}$ | @@AC_POWER@@ | kW |
| AC system | - | @@AC_GRID@@ | - |
| Rated / maximum output current | $I_{AC,nom}$ / $I_{AC,max}$ | @@AC_I_NOM@@ / @@AC_I_MAX@@ | A |

# Direct current engineering

## Temperature correction of the module voltages

Temperature-corrected values: $V_{oc}$ at @@DC_T_MIN@@ °C = @@DC_VOC_COLD@@ V; $V_{mp}$ at @@DC_T_MIN@@ °C = @@DC_VMP_COLD@@ V; $V_{mp}$ with cell at @@DC_T_CELL@@ °C = @@DC_VMP_HOT@@ V.

## Bounds of the number of modules in series

| **Verification** | **Result** |
|---|---|
| Maximum by input voltage (@@DC_VDC_MAX@@ V / @@DC_VOC_COLD@@ V) | @@DC_N_MAX_VOLTAGE@@ modules |
| Maximum by MPPT range (@@DC_MPPT_HIGH@@ V / @@DC_VMP_COLD@@ V) | @@DC_N_MAX_MPPT@@ modules |
| Minimum for full load (@@DC_VFULL@@ V / @@DC_VMP_HOT@@ V) | @@DC_N_MIN_FULL@@ modules |
| Minimum for the MPPT range (@@DC_MPPT_LOW@@ V / @@DC_VMP_HOT@@ V) | @@DC_N_MIN_MPPT@@ modules |

The admissible range is @@DC_N_MIN_FULL@@ to @@DC_N_MAX@@ modules per string. Strings of **@@DC_LENGTHS@@ modules** are adopted; the @@DC_N@@ modules are distributed as follows: @@DC_PLAN@@. @@DC_PARALLEL_SENTENCE@@

![String voltage against the operating window of the inverter](./assets/voltage_window.png){ width=80% }

::: {custom-style="Anexo"}
Figure 5. String voltage against the operating window of the inverter.
:::

@@DC_WINDOW_COMMENT@@

## Electrical verification of the strings

The modules are numbered 1 to @@DC_N@@ along the @@DC_STRUCTURE_LENGTH@@ m of the structure, with a pitch of @@DC_PITCH@@ m. @@DC_INVERTER_PLACEMENT@@

@@DC_TABLE_STRINGS@@

@@DC_STRING_CHECK@@

![Grouping of the @@DC_N@@ modules into @@DC_STRING_COUNT@@ strings connected to the inverters](./assets/string_topology.png){ width=100% }

::: {custom-style="Anexo"}
Figure 6. Grouping of the @@DC_N@@ modules into @@DC_STRING_COUNT@@ strings connected to the inverters.
:::

The strings are numbered along the structure and run towards the inverters, at @@DC_INVERTER_HEIGHT@@ m above floor level. The end strings are those with the longest cable.

@@DC_WIRING@@

## Currents per MPPT

@@DC_TABLE_MPPT@@

@@DC_MPPT_COMMENT@@

## Sizing of the DC cables

Tinned copper solar conductor, double insulation, weather and UV resistant, for 1.5 kV DC (type H1Z2Z2-K according to EN 50618).

@@DC_TABLE_SECTIONS@@

The DC voltage drop limit is @@DC_DV_MAX@@ %; origin: @@DC_DROP_SOURCE@@.

@@DC_SECTION_COMMENT@@

![Voltage drop of each string with @@DC_SECTION@@ mm² cable](./assets/string_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figure 7. Voltage drop of each string with @@DC_SECTION@@ mm² cable.
:::

## DC protections

| **Element** | **Criterion** |
|---|---|
| String fuses | @@DC_FUSE_CRITERION@@ |
| DC switch-disconnector | One per inverter, rated @@DC_VDC_MAX@@ V DC, able to open the inputs under load; built into the inverter or external, with interlock |
| Surge protection | Type II DC surge arrester, @@DC_VDC_MAX@@ V; built into the inverter, to be verified in its documentation |
| Connectors | Compatible MC4 type, same brand and model in each pair, with the current and rated voltage of the conductor |
| Identification | Each string labelled with polarity, number and voltage at both ends |

# Alternating current engineering and coupling

## DC/AC oversizing ratio

| **Parameter** | **Value** |
|---|---|
| Strings per inverter (modules in series) | @@INV_PLAN@@ |
| DC/AC ratio | @@INV_RATIO@@ |
| Annual clipping loss | @@INV_CLIPPING@@ % (mean profile); @@INV_CLIPPING_BOOST@@ % (with irradiance +@@INV_BOOST_PCT@@ %) |
| Rated AC current, total | @@INV_IAC_NOM@@ A (max. @@INV_IAC_MAX@@ A) |
| Maximum PV input power | @@INV_UNIT_PDC_MAX@@ kW per inverter, used at @@INV_DC_USE_PCT@@ % |
| DC power when cold and clear | @@INV_COLD_DC@@ kW per inverter (at @@INV_COLD_CELL@@ °C and @@INV_PEAK_IRRADIANCE@@ W/m², without losses), @@INV_COLD_RELATION@@ @@INV_UNIT_PDC_MAX@@ kW |

@@INV_COLD_COMMENT@@

@@INV_PEAK_CONDITION@@

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figure 8. Mean-day DC power in December and June against the inverter capacity.
:::

@@INV_PEAK_COMMENT@@

## Sizing of the evacuation conductor

| **Verification** | **Result** |
|---|---|
| Inverters | @@AC_UNITS@@ × @@AC_POWER@@ kW, nominal current @@AC_I_NOM@@ A and maximum @@AC_I_MAX@@ A each |
| Design current | @@AC_I_MAX@@ A |
| Adopted cross-section | @@AC_SECTION@@ mm² @@AC_SECTION_NOTE@@ |
| Current-carrying capacity (with temperature and grouping factors) | @@AC_AMPACITY@@ A@@AC_AMPACITY_NOTE@@ |
| @@AC_POLES@@ thermal-magnetic circuit breaker adopted | @@AC_BREAKER@@ A, curve @@AC_CURVE@@ |
| $I_b \leq I_n \leq I_z$ | @@AC_I_MAX@@ ≤ @@AC_BREAKER@@ ≤ @@AC_AMPACITY@@ A: @@AC_COORDINATION@@@@AC_OVERLOAD@@ |
| Voltage drop (@@AC_L@@ m) | @@AC_DV_V@@ V = @@AC_DV_PCT@@ % (limit @@AC_DV_LIMIT@@ %): @@AC_DROP_RESULT@@ |

The AC voltage drop limit is @@AC_DV_LIMIT@@ %; origin: @@AC_DROP_SOURCE@@.

@@AC_ISOLATION@@

![Voltage drop of the @@AC_SECTION@@ mm² feeder with @@AC_I_MAX@@ A according to its length](./assets/feeder_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figure 9. Voltage drop of the @@AC_SECTION@@ mm² feeder with @@AC_I_MAX@@ A according to its length.
:::

@@AC_FEEDER_COMMENT@@

## Protection of the AC circuits

@@AC_BOARD_CONNECTION@@

![@@CLAUSE_AC_DIAGRAM@@](./assets/ac_single_line.png){ width=100% }

::: {custom-style="Anexo"}
Figure 10. @@CLAUSE_AC_DIAGRAM@@.
:::

@@CLAUSE_AC_NOTE@@

# Short-circuit, raceways, earthing and communications

## Short-circuit verification and selectivity of the protections

### Prospective short-circuit current

The upstream protective device of the switchboard has a breaking capacity of @@AC_ICC@@ kA @@CLAUSE_AC_ICC_SOURCE@@. @@SC_BASIS@@ The contribution of the inverters is limited (about @@AC_ICC_FACTOR@@ times their rated current) and does not determine the breaking capacity.

### Breaking capacity and thermal check of the conductors

@@OPEN_SHORT_CIRCUIT@@

### Selectivity of the protections

@@OPEN_SELECTIVITY@@

## Sizing of the raceways

### Cable routing

The feeders run in metal cable tray from the inverters at +@@AC_INVERTER_HEIGHT@@ m to the switchboard, separated from the DC conductors, with circuit identification at each end. The DC conductors run along the rails under the modules, fixed with UV-resistant clips.

### Raceway fill

@@OPEN_RACEWAYS@@

## Earthing and protection against lightning

@@PE_CLAUSE_EARTH_INTRO@@

The protection against indirect contact depends on the earthing arrangement (@@PE_EARTHING@@, @@PE_UNITS@@ inverters): the arrangement determines which device disconnects the supply on a fault and which value of the earth electrode resistance or of the fault loop impedance must be verified.

### Equipotential bonding and protective conductors

- Module frames and rails bonded to each other and to the earth grid with a copper conductor of at least @@DC_BONDING_SECTION@@ mm², with jumpers across expansion joints.
@@CLAUSE_AC_EARTH_GRID@@
@@CLAUSE_AC_EARTH_BONDING@@
- Type II surge arresters in @@AC_GENERATION_BOARD@@.

### Residual current protection

@@PE_CLAUSE_EARTH_RCD@@

### Earth electrode resistance

@@PE_CLAUSE_EARTH_FAULT@@

### Lightning risk assessment

@@OPEN_LIGHTNING@@

## Communications, monitoring and export control

### Metering and export control

@@AC_METERING@@

| **Element** | **Value** |
|---|---|
@@CLAUSE_AC_FLOW@@

### Communications architecture

@@OPEN_COMMUNICATIONS@@

# General summary of checks

@@SUMMARY_TABLE@@

![Use of each verified limit](./assets/limit_utilisation.png){ width=90% }

::: {custom-style="Anexo"}
Figure 11. Use of each verified limit: calculated value against its limit; open checks and those measured on site are not plotted.
:::

# General installation and operational safety criteria

1. **String routing.** The positive and negative conductors of each string are laid together, so that both terminals are next to each other and the inductive loop area is reduced.
2. **Inverter location.** @@DC_INVERTER_LOCATION@@, at +@@DC_INVERTER_HEIGHT@@ m above floor level, keeping the ventilation clearances and the installation conditions of its manual.
3. **Signs.** Indelible signs are placed on the DC switchboard, @@AC_GENERATION_BOARD@@ and the connection switchboard, warning of the presence of two supply sources and of the need to isolate both before working.
4. **Tests before commissioning.** Check of polarity and $V_{oc}$ of each string, measurement of short-circuit current, measurement of insulation resistance (≥ 1 MΩ at @@DC_VDC_MAX@@ V), check of the continuity of the equipotential bonding and of the protective conductors, measurement of the earth electrode resistance and trip test of the residual current devices.

# Results

| **Parameter** | **Value** |
|---|---|
| Inverters | @@INV_ADOPTED_INVERTERS@@ |
| AC power | @@INV_AC_POWER@@ kW rated (@@INV_AC_POWER_MAX@@ kW maximum) |
| Array | @@DC_N@@ × @@DC_PMAX@@ Wp = @@DC_KWP@@ kWp |
| DC/AC ratio | @@INV_RATIO@@ |
| Annual energy clipping | @@INV_CLIPPING@@ % (mean profile); @@INV_CLIPPING_BOOST@@ % (with irradiance +@@INV_BOOST_PCT@@ %)@@INV_BOOST_CAVEAT@@ |
| Strings | @@DC_STRING_COUNT@@ (@@DC_PLAN@@) |
| MPPT used | @@DC_MPPT_USED@@ per inverter (of @@DC_MPPT_COUNT@@) |
| Maximum cold voltage (string of @@DC_NMAX@@) | @@DC_STRING_VOC_COLD@@ V |
| DC conductor | Solar @@DC_SECTION@@ mm² Cu, 1.5 kV DC; maximum drop @@DC_WORST_DROP@@ % |
| String fuses | @@DC_FUSE_RESULT@@ |
| Feeder per inverter | @@AC_CORES@@ × @@AC_SECTION@@ mm² Cu XLPE + PE @@AC_SECTION@@ mm²; drop @@AC_DV_PCT@@ % |
| AC protection per inverter | @@AC_POLES@@ circuit breaker @@AC_BREAKER@@ A, curve @@AC_CURVE@@ |
| Metering | @@AC_CT_COUNT@@ CT @@AC_CT@@ A at the service entrance |
| Earthing arrangement | @@PE_EARTHING@@ |
| Protection against indirect contact per inverter | @@PE_CLAUSE_EARTH_DEVICE@@ |
| Maximum earth electrode resistance | @@PE_RA_MAX@@ Ω |
@@CLAUSE_INV_DATA_ROWS@@

# Table of closed outputs to PV-CR-03 and PV-CR-04

| **Closed output** | **Adopted value** | **Destination document** |
|---|---|---|
| Model and number of modules ($P_{dc,inst}$) | @@MS_SELECTED_BRAND@@ @@MS_SELECTED_MODEL@@: @@INV_N@@ u (@@INV_KWP@@ kWp) | PV-CR-03 and PV-CR-04 |
| Dimensions and unit weight of the module | @@MS_SELECTED_LENGTH@@ × @@MS_SELECTED_WIDTH@@ × @@MS_SELECTED_THICKNESS@@ mm / @@MS_SELECTED_WEIGHT@@ kg | PV-CR-04 |
| Inverters ($P_{ac,nom}$) | @@INV_UNITS_SHORT@@ (@@INV_AC_POWER@@ kW) | PV-CR-03 |
| Maximum voltage drop in DC and AC | $\Delta V_{dc}$ = @@DC_WORST_DROP@@ % / $\Delta V_{ac}$ = @@AC_DV_PCT@@ % | PV-CR-03 |
| DC cable loss, weighted by power | @@DC_LOSS@@ % | PV-CR-03 |
| AC cable loss, at rated current | @@AC_LOSS@@ % | PV-CR-03 |

# Conclusions

@@INV_CONCLUSION@@

@@DC_CONCLUSION@@

@@AC_CONCLUSION@@

@@SUMMARY_VERDICT@@

@@CLAUSE_INV_CONCLUSION@@

The inverter location and the string lengths will be confirmed when the position of the load switchboard is defined. The @@PE_EARTHING@@ arrangement is protected as described; a licensed professional must verify the values on site before commissioning.

# References

@@CLAUSE_ED_REFERENCES@@
- Datasheets of the inverters @@INV_INVERTER_BRANDS@@ @@INV_INVERTER_MODELS@@ and of the module @@DC_MODULE_NAME@@.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Array | @@INV_N@@ modules of @@INV_MODULE_POWER@@ Wp (@@INV_KWP@@ kWp) |
| Voc / Vmp / Isc / Imp (STC) | @@DC_VOC@@ V / @@DC_VMP@@ V / @@DC_ISC@@ A / @@DC_IMP@@ A |
| Design temperature | @@DC_T_MIN@@ °C / @@DC_T_MAX@@ °C ambient |
| Grid | @@INV_GRID_SHORT@@ |
@@CLAUSE_INV_ANNEX_REGIME@@
| Load | @@INV_LOAD_SHORT@@ |
@@CLAUSE_INV_ANNEX_TYPE@@
| Adopted configuration | @@INV_UNITS_SHORT@@ (@@INV_AC_POWER@@ kW), DC/AC ratio @@INV_RATIO@@ |
@@CLAUSE_INV_ANNEX_BATTERY@@
| MPPT range | @@DC_MPPT_LOW@@ to @@DC_MPPT_HIGH@@ V (full load from @@DC_VFULL@@ V) |
| Inverter location | @@DC_INVERTER_LOCATION@@, +@@DC_INVERTER_HEIGHT@@ m above finished floor |
| Prospective short-circuit current | @@SC_SUMMARY@@ |
| AC conductor | Copper XLPE 0.6/1 kV, @@AC_CORES@@ × @@AC_SECTION@@ mm² + PE |
| Earthing arrangement | @@PE_EARTHING@@, residual current device of @@PE_RCD_MA@@ mA, $U_L$ = @@PE_TOUCH_V@@ V |

## Annex B - Graphical evidence

### Inverters

![Comparison between the inverter configurations analysed](./assets/configuration_comparison.png)

![Mean-day DC power in December and June against the inverter capacity](./assets/daily_power_curve.png)

@@CLAUSE_INV_FIGURE@@

### Direct current

![Grouping of the @@DC_N@@ modules into @@DC_STRING_COUNT@@ strings connected to the inverters](./assets/string_topology.png)

![String voltage against the operating window of the inverter](./assets/voltage_window.png)

![Voltage drop of each string with @@DC_SECTION@@ mm² cable](./assets/string_voltage_drop.png)

### Alternating current

![@@CLAUSE_AC_DIAGRAM@@](./assets/ac_single_line.png)

![Voltage drop of the @@AC_SECTION@@ mm² feeder with @@AC_I_MAX@@ A according to its length](./assets/feeder_voltage_drop.png)

### Checks

![Use of each verified limit](./assets/limit_utilisation.png)

### Calculation diagrams

![Calculation sequence of the inverter selection](./assets/inverter_sequence.png)

![Calculation sequence of the DC electrical design](./assets/dc_sequence.png)

![Calculation sequence of the AC electrical design](./assets/ac_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$, $P_{AC}$ | Array power and AC power | kWp, kW |
| $r$ | DC/AC ratio | - |
| $n$ | Modules per string | - |
| $V_{oc}$, $V_{mp}$ | Module voltages | V |
| $I_{sc}$, $I_{mp}$ | Module currents | A |
| $S$ | Conductor cross-section | mm² |
| $\Delta V$ | Voltage drop | % |
| $I_b$, $I_n$, $I_z$ | Design, protection and conductor currents | A |
| $I_{cc}$, $I_{cu}$ | Short-circuit current and breaking capacity | kA |
| $R_A$ | Earth electrode resistance | Ω |

## Annex D - General calculation methodology

The electrical design is not obtained from the total power of the array but from the compatibility of each link with the next: the array with the inverter, each string with the input it connects to, each conductor with the current it carries and with its protection, each protection with the fault current it must interrupt, and each exposed part with the device that disconnects it on a fault.

### Purpose of the methodology

The methodology compares alternative inverter configurations by the relation between DC and AC power, the maximum PV input and the annual energy clipping, and adopts the one that best meets the project requirements; it then determines the number of modules per string that respects the voltage and current limits of the inverter, sizes the DC and AC conductors and protections that correspond to that configuration, and defines the protection of people according to the earthing arrangement.

### General sequence

The calculation sequence of each part is the following:

![Calculation sequence of the inverter selection](./assets/inverter_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the inverter selection.
:::

@@CLAUSE_INV_SEQUENCE@@

![Calculation sequence of the DC electrical design](./assets/dc_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Calculation sequence of the DC electrical design.
:::

![Calculation sequence of the AC electrical design](./assets/ac_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 3. Calculation sequence of the AC electrical design.
:::

Each stage uses the results of the previous one: the adopted inverter sets the input limits; the number of modules per string defines the voltage and current per input, which determine the DC cross-section and protections; the output current of the inverters sizes the AC feeders and their protections; the short-circuit current sets the breaking capacity; and the earthing arrangement defines how people are protected.

### Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $P_{DC}$, $P_{AC}$ | Array power at STC and rated AC power | kWp, kW |
| $r$ | DC/AC ratio | - |
| $G_T$ | Irradiance on the array plane | W/m² |
| $T_c$ | Cell temperature | °C |
| $k_{DC}$ | DC loss factor | - |
| $\eta$ | European efficiency of the inverter | - |
| $\gamma$, $\gamma_{V_{oc}}$ | Power and voltage temperature coefficients | %/°C |
| $n$ | Modules per string | - |
| $V_{oc}$, $V_{mp}$ | Open-circuit and maximum power voltage | V |
| $I_{sc}$, $I_{mp}$ | Short-circuit and maximum power current | A |
| $\rho$ | Copper resistivity at @@DC_CONDUCTOR_TEMP@@ °C | Ω·mm²/m |
| $L$ | Circuit length | m |
| $S$ | Conductor cross-section | mm² |
| $\Delta V$ | Voltage drop | V, % |
| $I_b$ | AC design current | A |
| $I_n$ | Rated current of the protection | A |
| $I_z$ | Current-carrying capacity of the conductor | A |
| $I_2$ | Conventional operating current | A |
| $R$ | AC conductor resistance at 90 °C | Ω/km |
| $I_{cc}$ | Prospective short-circuit current | kA |
| $I_{cu}$ | Ultimate breaking capacity of the circuit breaker | kA |
| $k$ | Factor of the conductor material and insulation | A·s$^{1/2}$/mm² |
| $R_A$ | Earth electrode resistance of exposed conductive parts | Ω |
| $I_{\Delta n}$ | Rated residual operating current | A |
| $U_L$ | Conventional touch voltage limit | V |
| $N_g$ | Ground flash density | 1/(km²·year) |
| $R_1$, $R_T$ | Risk of loss of human life and tolerable risk | 1/year |

### Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| DC/AC ratio | Inverter sizing |
| Hourly profile of the mean day | Estimate of power clipping |
| Temperature correction of voltage | Module voltage when cold and hot |
| $I_b \leq I_n \leq I_z$ | Coordination between AC protection and conductor |
| $I_{cu} \geq I_{cc}$ | Breaking capacity of the protections |
| Earthing arrangement | Device of protection against indirect contact |
| Lightning risk assessment | Need for protection against lightning |
@@CLAUSE_INV_METHOD@@

The hourly profile is obtained with the transposition model of report PV-CR-01 and complemented with a case of instantaneous irradiance @@INV_BOOST_PCT@@ % higher, which represents the effect of cloud reflection (origin of the value: @@INV_BOOST_SOURCE@@). The voltage checks adopt the most unfavourable temperatures of each case, and the AC voltage drop limit of @@AC_DV_LIMIT@@ % secures the system performance.

### Formulation

#### DC/AC ratio and power clipping

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

Where:

- $r$: DC/AC ratio, **@@INV_RATIO@@**, with a maximum admitted of @@INV_MAX_DC_AC@@.
- $P_{DC,STC}$: power of the array at standard test conditions, @@INV_KWP@@ kWp.
- $P_{AC,nominal}$: rated AC power of the inverters, @@INV_AC_POWER@@ kW.

It is also verified that $P_{DC,STC} \leq P_{DC,max}$ of the inverter. The mean hourly profile of each month is estimated (tilt @@INV_TILT@@°, azimuth @@INV_AZIMUTH@@°); the DC power in each hour is

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

Where:

- $P_{DC}$: DC power of the array in each hour, in kW.
- $N$: number of modules, @@INV_N@@.
- $P_{STC}$: power of each module at standard test conditions, @@INV_MODULE_POWER@@ Wp.
- $G_T$: irradiance on the plane of the array in each hour, in W/m².
- $\gamma$: temperature coefficient of the module power, @@DC_G_PMAX@@ %/°C.
- $T_c$: cell temperature in each hour, in °C.
- $k_{DC}$: factor of the DC losses (soiling, mismatch, DC cables and others, according to the project criterion), @@INV_K_DC@@.

An inverter efficiency of @@INV_EFFICIENCY@@ % is adopted. The AC power is limited to the rated power of the equipment and the input power to its DC maximum. The mean profile does not contain the peaks due to cloud reflection, so the case with irradiance @@INV_BOOST_PCT@@ % higher is presented as a sensitivity: it is not an upper bound of the clipping at the peaks.

#### String length

Maximum by voltage (cold condition) and minimum by the operating range (hot condition):

$$ n_{max} \leq \frac{V_{dc,max}}{V_{oc,cold}} \qquad n_{max} \leq \frac{V_{MPPT,max}}{V_{mp,cold}} \qquad n_{min} \geq \frac{V_{MPPT,full\ load,min}}{V_{mp,hot}} $$

Where:

- $n_{max}$ and $n_{min}$: largest and smallest number of modules per string, @@DC_N_MAX@@ and @@DC_N_MIN_FULL@@.
- $V_{dc,max}$: maximum input voltage of the inverter, @@DC_VDC_MAX@@ V.
- $V_{oc,cold}$: open-circuit voltage of the module at the lowest temperature, @@DC_VOC_COLD@@ V.
- $V_{MPPT,max}$: highest voltage of the maximum power point tracking range, @@DC_MPPT_HIGH@@ V.
- $V_{mp,cold}$: maximum power voltage of the module at the lowest temperature, @@DC_VMP_COLD@@ V.
- $V_{MPPT,full\ load,min}$: lowest full-load input voltage of the inverter, @@DC_VFULL@@ V.
- $V_{mp,hot}$: maximum power voltage of the module at the highest cell temperature, @@DC_VMP_HOT@@ V.

#### DC conductors

$$ \Delta V = \frac{I_{mp} \cdot \rho \cdot L}{S} \qquad \Delta V\,[\%] = \frac{\Delta V}{n \cdot V_{mp}} \cdot 100 \qquad I_{design} = @@DC_CURRENT_FACTOR@@ \cdot I_{sc} = @@DC_ISC_DESIGN@@\;A \qquad I_{z} = I_{z,30°C} \cdot k_T $$

Where:

- $\Delta V$: voltage drop of the string, in V and as a percentage of its voltage.
- $I_{mp}$: current of the module at its maximum power point, @@DC_IMP@@ A.
- $\rho$: resistivity of copper at @@DC_CONDUCTOR_TEMP@@ °C, @@DC_RHO@@ Ω·mm²/m, obtained from its value at 20 °C, $\rho_{20}$ = @@DC_RHO20@@ Ω·mm²/m, with $\rho_T = \rho_{20}\,(234.5 + T)/(234.5 + 20)$ (IEC 60228, copper).
- $L$: total length of the circuit, out and return, in m.
- $S$: section of the conductor, in mm².
- $n$: number of modules of the string.
- $V_{mp}$: voltage of the module at its maximum power point, @@DC_VMP@@ V.
- $I_{sc}$: short-circuit current of the module, @@DC_ISC@@ A.
- $I_{z,30°C}$ and $k_T$: table ampacity of the conductor and its factor for the ambient temperature.

#### AC feeders

The design current $I_b$ is the maximum AC current of the inverter. Coordination between protection and conductor:

$$ I_b \leq I_n \leq I_z \qquad I_2 \leq @@AC_OVERLOAD_FACTOR@@\,I_z $$

Where:

- $I_b$: design current of the circuit, @@AC_I_MAX@@ A.
- $I_n$: rated current of the breaker, @@AC_BREAKER@@ A.
- $I_z$: ampacity of the conductor in the conditions of the site, @@AC_AMPACITY@@ A.
- $I_2$: conventional operating current of the breaker.

(conventional $I_2$ of the breaker and the limit of the standard: @@AC_OVERLOAD_SOURCE@@).

@@AC_DROP_TITLE@@:

$$ \Delta V = @@AC_DROP_FACTOR@@\cdot I_b \cdot L \cdot R \qquad \Delta V\,[\%] = \frac{\Delta V}{@@AC_LINE_VOLTAGE@@}\cdot 100 $$

Where:

- $\Delta V$: voltage drop of the feeder, @@AC_DV_V@@ V, that is @@AC_DV_PCT@@ %.
- $I_b$: design current, @@AC_I_MAX@@ A.
- $L$: length of the feeder, @@AC_L@@ m.
- $R$: resistance of the conductor at @@AC_R_TEMP@@ °C, @@AC_RESISTANCE@@ Ω/km.

#### Short circuit

The breaking capacity of each circuit breaker must be at least the prospective short-circuit current at its point of installation, and the let-through energy must not exceed what the conductor withstands:

$$ I_{cu} \geq I_{cc} \qquad I^2 t \leq k^2 S^2 $$

Where:

- $I_{cu}$: ultimate breaking capacity of the breaker.
- $I_{cc}$: prospective short-circuit current at the point of installation, @@AC_ICC@@ kA.
- $I^2 t$: specific energy the breaker lets through during the fault.
- $k$: constant of the conductor, after its material and insulation.
- $S$: section of the conductor, @@AC_SECTION@@ mm².

#### Earthing

In the TT arrangement the earth electrode resistance of the exposed conductive parts must satisfy $R_A \leq U_L / I_{\Delta n}$. The other arrangements do not use this criterion: the report states what must be verified instead.
