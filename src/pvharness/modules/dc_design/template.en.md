# Introduction

The purpose of this study is to define the DC electrical configuration of the photovoltaic array: the grouping of modules into strings, their connection to the inverter inputs and the selection of conductors and protections on the DC side.

The energy produced by the modules can only be delivered to the inverter if the voltage and current of each string stay within the equipment limits under all operating conditions. These conditions vary with temperature: on a cold clear morning the module voltage is at its maximum, and on a hot afternoon with warm cells it is at its minimum. The length of each string must be verified at both ends.

Besides the voltage limits, the design must ensure that the conductors carry the design current with a small voltage drop, and that the protections avoid hazards under faults, overvoltages or maintenance work.

The final result of the study is the string configuration, the conductor cross-section and the DC protections, which are input data for the AC design and for mounting on the structure.

# Design data

The DC design starts from the electrical characteristics of the module adopted in report FV-MC-02 and from the input limits of the inverter selected in report FV-MC-06. Both data sets are summarized below.

## Module

| **Parameter** | **Value** |
|---|---|
| Model | @@MODULE_NAME@@ |
| Pmax / Vmp / Imp (STC) | @@PMAX@@ Wp / @@VMP@@ V / @@IMP@@ A |
| Voc / Isc (STC) | @@VOC@@ V / @@ISC@@ A |
| Temperature coefficients Pmax / Voc | @@G_PMAX@@ / @@G_VOC@@ %/°C |
| Maximum series fuse | @@FUSE@@ A |
| Maximum system voltage | @@SYSTEM_V@@ V DC |
| Design ambient temperature, max. / min. | @@T_MAX@@ / @@T_MIN@@ °C |

Derived values (FV-MC-02): $V_{oc}$ at @@T_MIN@@ °C = @@VOC_COLD@@ V; $V_{mp}$ at @@T_MIN@@ °C = @@VMP_COLD@@ V; $V_{mp}$ with cell at @@T_CELL@@ °C = @@VMP_HOT@@ V.

## Inverter

@@INVERTER_SENTENCE@@

| **Parameter** | **Value** |
|---|---|
| Maximum input voltage | @@VDC_MAX@@ V |
| MPPT range | @@MPPT_LOW@@–@@MPPT_HIGH@@ V |
| Full-load voltage range | @@VFULL@@–@@MPPT_HIGH@@ V |
| MPPT / strings per MPPT | @@MPPT_COUNT@@ / @@STRINGS_PER_MPPT@@ |
| Maximum current per MPPT / maximum Isc | @@INV_I_MPPT@@ A / @@INV_ISC_MPPT@@ A |
| Maximum PV input power | @@INV_PDC_MAX@@ kW |

# General calculation methodology

The configuration of a photovoltaic array is not obtained from the total power but from the compatibility between each string and the inverter input it connects to.

## Purpose of the methodology

The methodology adopted determines the number of modules per string that respects the voltage and current limits of the inverter, and sizes the conductors and protections of that configuration.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the DC electrical design](./assets/dc_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the DC electrical design.
:::

Each stage uses the results of the previous one: the number of modules per string defines the voltage and current per input, and these determine the conductor cross-section and the protections.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $n$ | Modules per string | - |
| $V_{oc}$ | Open-circuit voltage | V |
| $V_{mp}$ | Maximum power voltage | V |
| $I_{sc}$ | Short-circuit current | A |
| $I_{mp}$ | Maximum power current | A |
| $\gamma_{V_{oc}}$ | Voltage temperature coefficient | %/°C |
| $T_{min}$, $T_{c}$ | Minimum ambient and hot cell temperature | °C |
| $\rho$ | Copper resistivity at @@CONDUCTOR_TEMP@@ °C | Ω·mm²/m |
| $L$ | Circuit length (out and return) | m |
| $S$ | Conductor cross-section | mm² |
| $\Delta V$ | Voltage drop | V, % |
| $I_z$ | Current-carrying capacity of the conductor | A |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Temperature correction of voltage | Module voltage when cold and hot |
| IEC 62548 | Design of photovoltaic arrays |
| EN 50618 | 1.5 kV DC solar cables |
| IEC 60364-5-52 | Current-carrying capacity of conductors |
| AEA 90364-7-712 | Protections and isolation on the DC side |

These criteria are usual practice in photovoltaic engineering and are applied conservatively, adopting the most unfavourable temperature conditions for each verification.

## Formulation

### String length

Maximum by voltage (cold condition):

$$ n_{max} \leq \frac{V_{dc,max}}{V_{oc,cold}} \qquad\text{and}\qquad n_{max} \leq \frac{V_{MPPT,max}}{V_{mp,cold}} $$

Minimum by the operating range (hot condition):

$$ n_{min} \geq \frac{V_{MPPT,full\ load,min}}{V_{mp,hot}} $$

### Voltage drop

$$ \Delta V = \frac{I_{mp} \cdot \rho \cdot L}{S} \qquad \Delta V\,[\%] = \frac{\Delta V}{n \cdot V_{mp}} \cdot 100 $$

where $L$ is the total circuit length (out and return), $\rho = @@RHO@@\;\Omega\cdot mm^2/m$ at @@CONDUCTOR_TEMP@@ °C and $S$ is the cross-section.

### Design current of the conductors

$$ I_{design} = @@CURRENT_FACTOR@@ \cdot I_{sc} = @@ISC_DESIGN@@\;A \qquad I_{z} = I_{z,30°C} \cdot k_T $$

## Scope of the methodology

This report defines the DC configuration of the array, from the modules to the inverter inputs. It does not include:

- the design of the AC side;
- inverter selection;
- structural verification of the cable fixing;
- the sizing of the battery bank.

These analyses are developed in specific complementary reports.

# Calculation

## String length

| **Verification** | **Result** |
|---|---|
| Maximum by input voltage (@@VDC_MAX@@ V / @@VOC_COLD@@ V) | @@N_MAX_VOLTAGE@@ modules |
| Maximum by MPPT range (@@MPPT_HIGH@@ V / @@VMP_COLD@@ V) | @@N_MAX_MPPT@@ modules |
| Minimum for full load (@@VFULL@@ V / @@VMP_HOT@@ V) | @@N_MIN_FULL@@ modules |
| Minimum for the MPPT range (@@MPPT_LOW@@ V / @@VMP_HOT@@ V) | @@N_MIN_MPPT@@ modules |

The admissible range is @@N_MIN_FULL@@ to @@N_MAX@@ modules per string. Strings of **@@LENGTHS@@ modules** are adopted; the @@N@@ modules are distributed as follows: @@PLAN@@. @@PARALLEL_SENTENCE@@

![String voltage against the operating window of the inverter](./assets/voltage_window.png){ width=80% }

::: {custom-style="Anexo"}
Figure 2. String voltage against the operating window of the inverter.
:::

@@WINDOW_COMMENT@@

> **Note.** The admissible range of modules per string is @@N_MIN_FULL@@ to @@N_MAX@@.

## Adopted configuration

The modules are numbered 1 to @@N@@ along the @@STRUCTURE_LENGTH@@ m of the structure, with a pitch of @@PITCH@@ m. @@INVERTER_PLACEMENT@@

@@TABLE_STRINGS@@

@@STRING_CHECK@@

![Grouping of the @@N@@ modules into @@STRING_COUNT@@ strings connected to the inverters](./assets/string_topology.png){ width=100% }

::: {custom-style="Anexo"}
Figure 3. Grouping of the @@N@@ modules into @@STRING_COUNT@@ strings connected to the inverters.
:::

The strings are numbered along the structure and run towards the inverters, at @@INVERTER_HEIGHT@@ m above floor level. The end strings are those with the longest cable.

## Currents per MPPT

@@TABLE_MPPT@@

@@MPPT_COMMENT@@

## Conductor cross-section

Tinned copper solar conductor, double insulation, weather and UV resistant, for 1.5 kV DC (type H1Z2Z2-K according to EN 50618).

@@TABLE_SECTIONS@@

@@SECTION_COMMENT@@

![Voltage drop of each string with @@SECTION@@ mm² cable](./assets/string_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figure 4. Voltage drop of each string with @@SECTION@@ mm² cable.
:::

## DC protections

| **Element** | **Criterion** |
|---|---|
| String fuses | @@FUSE_CRITERION@@ |
| DC switch-disconnector | One per inverter, rated @@VDC_MAX@@ V DC, able to open the inputs under load; built into the inverter or external, with interlock |
| Surge protection | Type II DC surge arrester, @@VDC_MAX@@ V; built into the inverter, to be verified in its documentation |
| Connectors | Compatible MC4 type, same brand and model in each pair, with the current and rated voltage of the conductor |
| Equipotential bonding | Module frames and rails bonded to each other and to the earth grid with a copper conductor of at least @@BONDING_SECTION@@ mm², with jumpers across expansion joints |
| Identification | Each string labelled with polarity, number and voltage at both ends |
| Routing | The conductors run along the rails under the modules, fixed with UV-resistant clips; the positive and negative of each string are laid together to reduce the inductive loop area |

## Tests before commissioning

Check of polarity and $V_{oc}$ of each string, measurement of short-circuit current, measurement of insulation resistance (≥ 1 MΩ at @@VDC_MAX@@ V) and check of equipotential bonding continuity.

# Results

| **Parameter** | **Value** |
|---|---|
| Modules | @@N@@ × @@PMAX@@ Wp = @@KWP@@ kWp |
| Inverters | @@INVERTERS_SHORT@@ |
| Strings | @@STRING_COUNT@@ (@@PLAN@@) |
| MPPT used | @@MPPT_USED@@ per inverter (of @@MPPT_COUNT@@) |
| Maximum cold voltage (string of @@NMAX@@) | @@STRING_VOC_COLD@@ V |
| Conductor | Solar @@SECTION@@ mm² Cu, 1.5 kV DC |
| Maximum voltage drop | @@WORST_DROP@@ % |
| String fuses | @@FUSE_RESULT@@ |

# Conclusions

@@CONCLUSION@@

The inverter location and the string lengths will be confirmed when the position of the load switchboard is defined.

# References

- IEC 62548. *Photovoltaic (PV) arrays – Design requirements*.
- EN 50618. *Electric cables for photovoltaic systems*.
- AEA 90364-7-712. *Electrical installations in buildings – Solar photovoltaic power supply systems*.
- Datasheet of the inverter @@INVERTER_NAME@@ and of the module @@MODULE_NAME@@.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Module | @@MODULE_NAME@@, @@PMAX@@ Wp |
| Voc / Vmp / Isc / Imp (STC) | @@VOC@@ V / @@VMP@@ V / @@ISC@@ A / @@IMP@@ A |
| Design temperature | @@T_MIN@@ °C / @@T_MAX@@ °C ambient |
| Inverters | @@INVERTERS_SHORT@@ |
| MPPT range | @@MPPT_LOW@@ to @@MPPT_HIGH@@ V (full load from @@VFULL@@ V) |
| Maximum input voltage | @@VDC_MAX@@ V |
| Inverter location | @@INVERTER_LOCATION@@, +@@INVERTER_HEIGHT@@ m above finished floor |
| Strings | @@STRING_COUNT@@ strings of @@LENGTHS@@ modules |

## Annex B - Graphical evidence

### String configuration

![Grouping of the @@N@@ modules into @@STRING_COUNT@@ strings connected to the inverters](./assets/string_topology.png)

### Voltage and drop verifications

![String voltage against the operating window of the inverter](./assets/voltage_window.png)

![Voltage drop of each string with @@SECTION@@ mm² cable](./assets/string_voltage_drop.png)

### Calculation diagrams

![Calculation sequence of the DC electrical design](./assets/dc_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $n$ | Modules per string | - |
| $V_{oc}$ | Open-circuit voltage | V |
| $V_{mp}$ | Maximum power voltage | V |
| $I_{sc}$ | Short-circuit current | A |
| $I_{mp}$ | Maximum power current | A |
| $\rho$ | Copper resistivity | Ω·mm²/m |
| $L$ | Circuit length | m |
| $S$ | Cross-section | mm² |
| $\Delta V$ | Voltage drop | % |
| $I_z$ | Current-carrying capacity | A |
