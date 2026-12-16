# Introduction

This document sets the AC power the plant must deliver at the reporting conditions of the capacity test, by the method of ASTM E2848, and its acceptance criterion. It also defines the quantities the monitoring system measures to IEC 61724-1, with the number of sensors that corresponds to the installed power.

# Design data

| Parameter | Value |
|------------|---------|
| Array power, $P_{STC}$ | @@KWP@@ kWp |
| AC rating of the inverters, $P_{ac,n}$ | @@AC_KW@@ kW |
| Power temperature coefficient, $\gamma$ | @@G_PMAX@@ %/°C |
| Nominal module operating temperature, NMOT | @@NMOT@@ °C (@@NMOT_AMB@@ °C, @@NMOT_G@@ W/m²) |
| DC losses, $L_{dc}$ | @@DC_LOSS@@ % |
| Inverter efficiency, $\eta$ | @@ETA@@ % |
| AC losses, $L_{ac}$ | @@AC_LOSS@@ % |
| Reporting irradiance, $E_{RC}$ | @@E_RC@@ W/m² |
| Reporting ambient temperature, $T_{RC}$ | @@T_RC@@ °C |
| Source of the reporting conditions | @@RC_SOURCE@@ |
| Additional derate during the test, $L_t$ | @@DERATE@@ % |
| Acceptance tolerance | @@TOLERANCE@@ % |
| Minimum irradiance of valid data | @@MIN_G@@ W/m² |
| Test duration | @@DAYS@@ days |
| Source of the test criterion | @@ACC_SOURCE@@ |
| Monitoring system class | @@CLASS@@ (@@CLASS_SOURCE@@) |

# General calculation methodology

During the stated period the test records the AC power, the plane-of-array irradiance, the ambient temperature and the wind speed. The ASTM E2848 regression is fitted to the valid data and evaluated at the reporting conditions; that measured power is compared with the expected one. Where:

- $T_c$: cell temperature at the reporting conditions;
- $P_{dc}$: expected DC power;
- $P_{exp}$: expected AC power;
- $P_{ac,meas}$: measured power, evaluated with the regression at the reporting conditions.

$$
T_c = T_{RC} + (NMOT - T_{NMOT}) \frac{E_{RC}}{E_{NMOT}}
$$

$$
P_{dc} = P_{STC} \, \frac{E_{RC}}{1000} \left[ 1 + \frac{\gamma}{100} (T_c - 25) \right] (1 - L_{dc}) (1 - L_t)
$$

$$
P_{exp} = \min \left( P_{ac,n},\; P_{dc} \, \eta \, (1 - L_{ac}) \right)
$$

The test is passed when $P_{ac,meas} \ge P_{exp} \, (1 - tolerance)$.

# Calculation

| Quantity | Value |
|------------|---------|
| Cell temperature, $T_c$ | @@CELL@@ °C |
| Expected DC power, $P_{dc}$ | @@DC_KW@@ kW |
| Expected AC power, $P_{exp}$ | @@EXPECTED@@ kW |

@@LIMITED@@

# Results

## Acceptance criterion of the capacity test

The plant passes the test if the power measured at the reporting conditions reaches at least **@@ACCEPTANCE@@ kW**.

## Sensors of the monitoring system

@@TABLE_SENSORS@@

# Conclusions

The expected power at the reporting conditions is @@EXPECTED@@ kW and the minimum acceptable @@ACCEPTANCE@@ kW. The monitoring system records the quantities listed to verify the test and to follow the performance during operation.

# References

- ASTM E2848: Standard Test Method for Reporting Photovoltaic Non-Concentrator System Performance.
- IEC 61724-1: Photovoltaic system performance. Part 1: Monitoring.
- Calculation reports PV-CR-02 and PV-CR-03 of this project.

# Annexes

## Annex A - Input information

The reporting conditions, the tolerance, the valid data criteria, the monitoring class and the sensors per MWp are project inputs, with their source.
