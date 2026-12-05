# Introduction

This study determines the energy demand, the battery bank and the monthly balance of a @@KWP@@ kWp photovoltaic system, @@SYSTEM@@.

# Design data

@@TABLE_LOADS@@

| **Parameter** | **Value** |
|---|---|
| Admissible depth of discharge | @@DOD_PCT@@ % |
| Charge and discharge efficiency | @@CHARGE_PCT@@ % and @@DISCHARGE_PCT@@ % |
| Inverter efficiency | @@INVERTER_PCT@@ % |
| Capacity of each battery | @@UNIT_KWH@@ kWh |
| Days of autonomy (off-grid system) | @@AUTONOMY_DAYS@@ |
| Backup hours (hybrid system) | @@BACKUP_HOURS@@ |
| Performance ratio of the array | @@PR@@ |
| Backup generator | @@GENERATOR@@ |

# General calculation methodology

The daily demand is the sum, for every load, of quantity times power times hours of use. The continuous power accounts for simultaneity, and the starting power adds the largest peak of one device. The inverter is sized on the continuous power with a margin of @@MARGIN@@.

In an off-grid system the bank stores the demand of the days of autonomy; in a hybrid one, the power of the essential loads during the backup hours. Both are corrected by the depth of discharge and the discharge and inverter efficiencies.

The balance compares, for the average day of every month, the generated energy with the needed energy. All the energy passes through the battery, which is conservative. It does not describe runs of cloudy days: those are covered by the adopted autonomy.

# Calculation

## Demand

| **Result** | **Value** |
|---|---|
| Total daily energy | @@DAILY_KWH@@ kWh |
| Daily energy of essential loads | @@ESSENTIAL_KWH@@ kWh |
| Continuous power | @@CONTINUOUS_KW@@ kW |
| Essential continuous power | @@ESSENTIAL_KW@@ kW |
| Power with starting peak | @@SURGE_KW@@ kW |

## Monthly balance

@@TABLE_MONTHS@@

# Results

| **Result** | **Value** |
|---|---|
| Minimum inverter power | @@INVERTER_KW@@ kW |
| Required bank capacity | @@REQUIRED_KWH@@ kWh |
| Adopted bank | @@UNITS@@ batteries, @@INSTALLED_KWH@@ kWh |
| Discharge rate | @@DISCHARGE_C@@ C (maximum @@MAX_C@@ C) |
| Critical month | @@WORST_MONTH@@ |
| Photovoltaic power needed in the critical month | @@PV_REQUIRED@@ kWp |
| Annual surplus | @@SURPLUS@@ kWh |
| Annual deficit | @@DEFICIT@@ kWh |

# Conclusions

@@VERDICT@@

# References

- Solar resource and layout reports of this project.
- Load and equipment data included in the project data.

# Annexes

## Annex A - Scope

The selection of the inverter, the charge controller and the battery protection, and the hourly simulation, are outside this study.
