# Introduction

This protocol sets out the commissioning tests of the photovoltaic system to IEC 62446-1, and the values each string must show to be accepted. Its expected values come from the electrical design (PV-CR-02) and the module datasheet; the measurement columns are left blank to be filled in on site.

# Design data

| Parameter | Value |
|------------|---------|
| PV module | @@MODULE@@ |
| Open-circuit voltage at standard test conditions, $V_{oc}$ | @@VOC@@ V |
| Short-circuit current at standard test conditions, $I_{sc}$ | @@ISC@@ A |
| Temperature coefficient of $V_{oc}$, $\gamma_{V}$ | @@G_VOC@@ %/°C |
| Temperature coefficient of $I_{sc}$, $\gamma_{I}$ | @@G_ISC@@ %/°C |
| Inverters | @@INVERTERS@@ × @@INVERTER@@ |
| Strings | @@STRINGS@@ |
| Earthing system | @@EARTHING@@ |
| Reference test irradiance, $G_{ref}$ | @@G_REF@@ W/m² |
| Reference cell temperature, $T_{ref}$ | @@T_REF@@ °C |
| Source of the reference conditions | @@REF_SOURCE@@ |
| Tolerance of $V_{oc}$ / of $I_{sc}$ | ± @@TOL_VOC@@ % / ± @@TOL_ISC@@ % |
| Source of the tolerances | @@TOL_SOURCE@@ |

# General calculation methodology

The tests follow the IEC 62446-1 sequence for category 1, with the system disconnected from the grid and the DC switches open:

1. Visual inspection of modules, structure, wiring, protection, labelling and signs.
2. Continuity of the protective and equipotential bonding conductors.
3. Polarity of each string before it is connected to the inverter.
4. Open-circuit voltage of each string.
5. Short-circuit current, or operating current, of each string.
6. Functional tests of switches, protection and inverters, including disconnection on loss of the grid.
7. Insulation resistance of the DC circuits.

Each measurement is compared with its expected value, calculated for the test conditions. Where:

- $n$: modules in series in the string;
- $V_{oc}$, $I_{sc}$: module values at standard test conditions;
- $\gamma_{V}$, $\gamma_{I}$: temperature coefficients of the module, in %/°C;
- $G$, $T_c$: plane-of-array irradiance and cell temperature during the measurement.

$$
V_{oc,exp} = n \, V_{oc} \left[ 1 + \frac{\gamma_{V}}{100} (T_c - 25) \right]
$$

$$
I_{sc,exp} = I_{sc} \, \frac{G}{1000} \left[ 1 + \frac{\gamma_{I}}{100} (T_c - 25) \right]
$$

The change of $V_{oc}$ with irradiance is small and stays within the tolerance. When the site conditions differ from the reference ones, the expected values are recalculated with the same expressions.

# Calculation

## System voltage and insulation test

The system voltage is taken as @@VOLTAGE_BASIS@@: @@SYSTEM_VOLTAGE@@ V. The test table adopted is the following (source: @@INSULATION_SOURCE@@).

@@TABLE_INSULATION@@

@@INSULATION_APPLIED@@

# Results

## Expected values and record per string

Values calculated for $G_{ref}$ = @@G_REF@@ W/m² and $T_{ref}$ = @@T_REF@@ °C.

@@TABLE_STRINGS@@

## Insulation test record

@@TABLE_INSULATION_RECORD@@

# Conclusions

The system is accepted when every string shows the right polarity, its voltage and current fall within the band given and the insulation resistance exceeds the minimum, and the inspection and functional tests are passed. A value outside the band is investigated before the string is connected. The completed and signed protocol is part of the handover documentation.

# References

- IEC 62446-1: Photovoltaic (PV) systems. Requirements for testing, documentation and maintenance. Part 1: Grid connected systems.
- Calculation report PV-CR-02 of this project.

# Annexes

## Annex A - Input information

The reference values, the tolerances and the insulation test table are project inputs, with the source stated in each case.
