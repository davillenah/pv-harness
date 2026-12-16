# Introduction

This report assesses a battery in the grid-connected system to raise self-consumption: how much more PV energy the site uses, how much the export and the purchase from the grid fall, and how many cycles the battery makes a year.

# Design data

| Parameter | Value |
|------------|---------|
| Usable battery energy, $E_b$ | @@USABLE@@ kWh |
| Charge and discharge power, $P_b$ | @@POWER@@ kW |
| Round-trip efficiency, $\eta_{rt}$ | @@ETA_RT@@ % |
| Source of the battery data | @@SOURCE@@ |
| Yearly PV production (PV-CR-03) | @@PV@@ kWh |
| Yearly site consumption | @@LOAD@@ kWh |

# General calculation methodology

For the mean day of each month the PV power of every hour (PV-CR-03) and the declared 24 h load profile are taken. Each hour the PV surplus over the load charges the battery and the deficit discharges it, within its power and its usable energy. The round-trip efficiency is split equally between charge and discharge. Where:

- $SOC$: energy stored at the end of the hour;
- $C$, $D$: energy charged and discharged in the hour;
- $\eta$: charge and discharge efficiency.

$$
\eta = \sqrt{\eta_{rt}} \qquad SOC_{h} = SOC_{h-1} + C \, \eta - \frac{D}{\eta}
$$

The mean day is repeated until the charge at midnight settles, and the result is multiplied by the days of the month. Self-consumption is the share of the production the site uses, directly or through the battery; autarky, the share of the consumption covered by PV energy.

# Calculation

| Yearly energy | Without battery [kWh] | With battery [kWh] |
|------------|---------:|---------:|
| Direct use of the production | @@DIRECT@@ | @@DIRECT@@ |
| Charged into the battery | – | @@CHARGED@@ |
| Delivered by the battery | – | @@DISCHARGED@@ |
| Exported to the grid | @@EXPORT_0@@ | @@EXPORT_1@@ |
| Bought from the grid | @@IMPORT_0@@ | @@IMPORT_1@@ |

The battery losses add up to @@LOSS@@ kWh a year.

# Results

| Indicator | Without battery | With battery |
|------------|---------:|---------:|
| Self-consumption of the production | @@SC_0@@ % | @@SC_1@@ % |
| Autarky of the site | @@AU_0@@ % | @@AU_1@@ % |
| Equivalent cycles a year | – | @@CYCLES@@ |

# Conclusions

With the battery adopted, self-consumption rises from @@SC_0@@ % to @@SC_1@@ % and autarky from @@AU_0@@ % to @@AU_1@@ %, with @@CYCLES@@ equivalent cycles a year. The mean day smooths the variation between days, so the result is an estimate; the degradation of the battery with cycling must be checked against the manufacturer's warranty.

# References

- Calculation report PV-CR-03 of this project (production and load profile).
- Battery datasheet, as stated.

# Annexes

## Annex A - Input information

The battery data are project inputs, with their source.
