# Introduction

The purpose of this study is to define the AC electrical design of the photovoltaic system: the feeders that connect the inverters to the load switchboard, the protections that guarantee the safety of people and equipment, the metering needed to prevent exporting energy to the grid, and the earthing.

The alternating current delivered by the inverters joins a switchboard that already supplies the main load (@@LOAD@@) and receives energy from the utility. The design must therefore solve not only conductor sizing but also coordination with the existing protections, behaviour under faults and control of the direction of power flow.

The system operates with a @@EARTHING@@ earthing arrangement, which conditions protection against indirect contact: in this arrangement safety depends on the residual current devices and on the value of the earth electrode resistance of the exposed conductive parts.

The final result of the study is the definition of the feeders, protections, zero export metering and earthing that allow the array to be connected safely to the load switchboard.

# Design data

The AC design input data come from the inverter selection (report FV-MC-06), the equipment location and the conditions of the existing installation reported by the client.

| **Parameter** | **Value** |
|---|---|
| System | @@GRID@@ |
| Inverters | @@UNITS@@ × @@POWER@@ kW, nominal current @@I_NOM@@ A and maximum @@I_MAX@@ A each |
| Feeder length from each inverter to the switchboard (max.) | @@L@@ m |
| Conductor | @@CONDUCTOR@@ |
| Adopted cross-section | @@SECTION@@ mm² @@SECTION_NOTE@@ |
| Resistance at @@R_TEMP@@ °C | @@RESISTANCE@@ Ω/km |
| Current-carrying capacity (with temperature and grouping factors) | @@AMPACITY@@ A |

# General calculation methodology

The design of an AC feeder is based on the current it must carry, the installation conditions and the behaviour of the protections under overload and short circuit.

## Purpose of the methodology

The methodology verifies that each feeder simultaneously meets the current-carrying capacity, the permissible voltage drop and the coordination with its protection, and defines the safety measures of the TT arrangement.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the AC electrical design](./assets/ac_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the AC electrical design.
:::

The results of each stage condition the following ones: the inverter current determines the protection, the protection determines the conductor and its voltage drop, and the TT arrangement defines the residual current devices and the earthing.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $I_b$ | Design current | A |
| $I_n$ | Rated current of the protection | A |
| $I_z$ | Current-carrying capacity of the conductor | A |
| $I_2$ | Conventional operating current | A |
| $R$ | Conductor resistance at 90 °C | Ω/km |
| $L$ | Feeder length | m |
| $\Delta V$ | Voltage drop | V, % |
| $R_A$ | Earth electrode resistance of exposed conductive parts | Ω |
| $I_{\Delta n}$ | Rated residual operating current | A |
| $I_{cc}$ | Prospective short-circuit current | kA |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| AEA 90364 | Electrical installations in buildings |
| AEA 90364-7-712 | Photovoltaic systems |
| IEC 60364-5-52 | Selection of wiring systems and current-carrying capacity |
| IEC 60364-4-41 | Protection against electric shock (TT arrangement) |

The coordination criterion $I_b \leq I_n \leq I_z$ guarantees that the conductor is protected against overload, and the voltage drop limit of @@DV_LIMIT@@ % secures the system performance.

## Formulation

Design current $I_b$ = maximum AC current of the inverter. Coordination between protection and conductor:

$$ I_b \leq I_n \leq I_z \qquad I_2 \leq 1.45\,I_z $$

@@DROP_TITLE@@:

$$ \Delta V = @@DROP_FACTOR@@\cdot I_b \cdot L \cdot R \qquad \Delta V\,[\%] = \frac{\Delta V}{@@LINE_VOLTAGE@@}\cdot 100 $$

## Scope of the methodology

This report defines the AC design between the inverters and the load switchboard. It does not include:

- the main load (@@LOAD@@);
- the utility service entrance and metering;
- the sizing of the battery bank;
- the DC side.

These analyses are developed in specific complementary reports.

# Calculation

## Inverter feeders

| **Verification** | **Result** |
|---|---|
| Design current | @@I_MAX@@ A |
| @@POLES@@ thermal-magnetic circuit breaker adopted | @@BREAKER@@ A, curve @@CURVE@@ |
| $I_b \leq I_n \leq I_z$ | @@I_MAX@@ ≤ @@BREAKER@@ ≤ @@AMPACITY@@ A: @@COORDINATION@@ |
| Voltage drop (@@L@@ m) | @@DV_V@@ V = @@DV_PCT@@ % (limit @@DV_LIMIT@@ %): @@DROP_RESULT@@ |

Each inverter has its own feeder, circuit breaker and isolation at the switchboard, so it can be isolated without affecting the other.

![Voltage drop of the @@SECTION@@ mm² feeder with @@I_MAX@@ A according to its length](./assets/feeder_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figure 2. Voltage drop of the @@SECTION@@ mm² feeder with @@I_MAX@@ A according to its length.
:::

@@FEEDER_COMMENT@@

## Connection to the load switchboard

@@BOARD_CONNECTION@@

![Simplified single-line diagram of the zero-export photovoltaic system](./assets/ac_single_line.png){ width=100% }

::: {custom-style="Anexo"}
Figure 3. Simplified single-line diagram of the zero-export photovoltaic system.
:::

> **Note.** The battery bank is shown on the diagram for guidance: the installation is prepared to receive it, but it is not included at this stage.

## Residual current protection

In the @@EARTHING@@ arrangement the residual current device is mandatory: one device per inverter, with a sensitivity of @@RCD_MA@@ mA and a class compatible with the DC leakage current of the equipment, as stated by the manufacturer (the inverters include residual current monitoring).

## Short circuit

A prospective short-circuit current of @@ICC@@ kA is adopted, equal to the breaking capacity of the upstream protective device of the switchboard (client data). It is a conservative assumption and not the short-circuit current available at the connection point, which must be requested from the utility or calculated with the service entrance data; if it proved higher, the breaking capacities must be reviewed. The inverter and generation circuit breakers are selected with a breaking capacity of not less than @@ICC@@ kA. The contribution of the inverters is limited (about @@ICC_FACTOR@@ times their rated current) and does not determine the breaking capacity.

## Zero export

@@METERING@@

## Earthing

- The protective conductors of the inverters are connected to the earthing bar of the switchboard and to the existing earth grid, with a minimum cross-section of @@SECTION@@ mm².
- The steel structure, the rails and the module frames are bonded to the same grid (see FV-MC-07).
- The earthing arrangement is @@EARTHING@@. Protection against indirect contact is provided by the residual current devices, so the earth electrode resistance of the exposed conductive parts must satisfy R_A ≤ @@TOUCH_V@@ V / I_Δn = @@TOUCH_V@@ V / @@RCD_A@@ A = @@RA_MAX@@ Ω. Earth continuity and resistance are measured and verified before commissioning.
- Type II surge arresters in the generation switchboard.

## Cable routing

The feeders run in metal cable tray from the inverters at +@@INVERTER_HEIGHT@@ m to the switchboard, separated from the DC conductors, with circuit identification at each end.

# Results

| **Parameter** | **Value** |
|---|---|
| Feeder per inverter | @@CORES@@ × @@SECTION@@ mm² Cu XLPE + PE @@SECTION@@ mm² |
| Protection per inverter | @@POLES@@ circuit breaker @@BREAKER@@ A, curve @@CURVE@@ + residual current device |
| Maximum voltage drop | @@DV_PCT@@ % |
| Metering | @@CT_COUNT@@ CT @@CT@@ A at the service entrance |
| Export protection | Inverter limitation + reverse power relay |

# Conclusions

@@CONCLUSION@@

# References

- AEA 90364-7-712. *Solar photovoltaic power supply systems*.
- AEA 90364-7-771. *Electrical installations in dwellings, offices and commercial premises*.
- IEC 60364-5-52. *Selection and erection of wiring systems*.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| System | @@GRID@@ |
| Earthing arrangement | @@EARTHING@@ |
| Inverters | @@UNITS@@ × @@POWER@@ kW, nominal current @@I_NOM@@ A and maximum @@I_MAX@@ A |
| Feeder length | @@L@@ m at most |
| Prospective short-circuit current | @@ICC@@ kA (assumption: breaking capacity of the upstream protection; confirm with the utility) |
| Conductor | Copper XLPE 0.6/1 kV, @@CORES@@ × @@SECTION@@ mm² + PE |
| Inverter location | +@@INVERTER_HEIGHT@@ m above finished floor level |

## Annex B - Graphical evidence

### Electrical diagram

![Simplified single-line diagram of the zero-export photovoltaic system](./assets/ac_single_line.png)

### Voltage drop verification

![Voltage drop of the @@SECTION@@ mm² feeder with @@I_MAX@@ A according to its length](./assets/feeder_voltage_drop.png)

### Calculation diagrams

![Calculation sequence of the AC electrical design](./assets/ac_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $I_b$ | Design current | A |
| $I_n$ | Rated current of the protection | A |
| $I_z$ | Current-carrying capacity of the conductor | A |
| $R$ | Conductor resistance | Ω/km |
| $L$ | Feeder length | m |
| $\Delta V$ | Voltage drop | % |
| $R_A$ | Earth electrode resistance | Ω |
| $I_{\Delta n}$ | Rated residual operating current | A |
