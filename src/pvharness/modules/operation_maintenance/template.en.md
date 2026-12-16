# Introduction

This manual gathers the operation of the photovoltaic system, its preventive maintenance plan and the spare parts to keep in stock. The quantities come from the built design; the tasks, their intervals and the effort of each are inputs with their source, to be matched to the manufacturers' manuals.

# Design data

| Parameter | Value |
|------------|---------|
| Array power | @@KWP@@ kWp |
| PV modules | @@MODULES@@ × @@MODULE@@ |
| Strings | @@STRINGS@@ |
| Inverters | @@INVERTERS@@ × @@INVERTER@@ |
| Module product warranty | @@PRODUCT_WARRANTY@@ years |
| Module power warranty | @@PERFORMANCE_WARRANTY@@ years |

# General calculation methodology

## Operation

- **Start-up:** first close the DC switches of each inverter, then the AC breaker, following the inverter manual.
- **Shut-down:** first open the AC breaker, so that the inverter stops feeding, then the DC switches. The DC conductors stay live while there is daylight.
- **On an alarm or a fault:** look up the code in the inverter manual; any work on DC circuits is done with the string isolated and the absence of voltage verified.

## Maintenance plan

Each task applies to a scope of the design: the modules, the strings, the inverters or the whole system. Where:

- $n$: units of the scope;
- $m$: interval between interventions, in months;
- $h$: working hours per unit and intervention.

$$
f = \frac{12}{m} \qquad H = n \, f \, h
$$

$f$ is the number of interventions a year and $H$ the yearly working hours of the task. Spare parts are a percentage of the units of their scope, rounded up and never below the declared minimum.

# Calculation

## Preventive maintenance tasks

@@TABLE_TASKS@@

# Results

## Yearly effort

The plan adds up to @@ANNUAL_HOURS@@ working hours a year.

## Spare parts in stock

@@TABLE_SPARES@@

# Conclusions

Preventive maintenance takes @@ANNUAL_HOURS@@ hours a year with the intervals adopted. The periodic tests repeat those of commissioning (PV-COM-01), and their results are compared with the ones recorded then. The equipment warranties require the manufacturers' intervals, which prevail over this plan.

# References

- IEC 62446-1: Photovoltaic (PV) systems. Requirements for testing, documentation and maintenance. Part 1: Grid connected systems.
- IEC 62446-2: Photovoltaic (PV) systems. Requirements for testing, documentation and maintenance. Part 2: Grid connected systems. Maintenance of PV systems.
- Commissioning protocol PV-COM-01 of this project.

# Annexes

## Annex A - Input information

The tasks, their intervals and hours, and the spare part percentages are project inputs, with the source stated in each case.
