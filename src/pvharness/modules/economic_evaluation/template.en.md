# Introduction

## Purpose of this report

This report assesses the economic viability of the photovoltaic system: net present value (NPV), internal rate of return (IRR), payback period and levelized cost of energy (LCOE). It is for internal use and is not part of the client deliverable.

## Relation to other calculation reports

It takes as input FV-MC-03-L (array power of @@KWP@@ kWp), FV-MC-06 (equipment and quantities) and FV-MC-09 (annual production and degradation).

# Design data

| **Item** | **Value** |
|---|---|
| Array power | @@KWP@@ kWp |
| Production before degradation (P50) | @@E1@@ kWh |
| Accumulated production over @@YEARS@@ years | @@ACCUMULATED@@ kWh |
| Capital cost, O&M cost, tariff and discount rate | @@DATA_STATUS@@ |

@@PRODUCTION_BASIS@@

# General calculation methodology

The evaluation compares the initial investment with the annual cash flows produced by the generated energy, discounted at the adopted rate. The production of each year $t$ follows from the P50 production before degradation $E_{P50}$, the initial degradation $d_1$ and the annual degradation $d_a$:

$$ E_t = E_{P50} \left[1 - \frac{d_1 + d_a\,(t-1)}{100}\right] $$

The flow of each year is the value of the energy, with tariff $c$ and its escalation $e$, less the operation and maintenance cost:

$$ F_t = E_t\,c\,(1+e)^{t-1} - C_{OM} \qquad F_0 = -I_0 $$

# Calculation

The net present value at discount rate $i$ is

$$ NPV = \sum_{t=0}^{n} \frac{F_t}{(1+i)^t} $$

The internal rate of return is the rate that cancels the net present value. The payback period is the first year in which the sum of the undiscounted flows is no longer negative. The levelized cost of energy is

$$ LCOE = \frac{I_0 + \sum_{t=1}^{n} C_{OM}\,(1+i)^{-t}}{\sum_{t=1}^{n} E_t\,(1+i)^{-t}} $$

# Results

@@TABLE_INDICATORS@@

# Conclusions

@@CONCLUSION@@

# References

- Short, W., Packey, D. J., and Holt, T. (1995). *A Manual for the Economic Evaluation of Energy Efficiency and Renewable Energy Technologies*. NREL/TP-462-5173.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Array power | @@KWP@@ kWp |
| Production before degradation (P50) | @@E1@@ kWh |
| Evaluation period | @@YEARS@@ years |
| Economic data | @@DATA_STATUS@@ |

## Annex B - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $E_t$ | Production in year $t$ | kWh |
| $I_0$ | Capital cost | currency |
| $C_{OM}$ | Annual operation and maintenance cost | currency |
| $c$ | Energy tariff | currency/kWh |
| $i$ | Discount rate | - |
| $n$ | Evaluation period | years |
