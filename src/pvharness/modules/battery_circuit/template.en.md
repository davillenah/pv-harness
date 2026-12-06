# Introduction

This study sizes the direct current circuit of the battery bank: currents, protection and conductor.

# Design data

| **Parameter** | **Value** |
|---|---|
| Nominal / lowest voltage of the bank | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Inverter power | @@INVERTER_KW@@ kW |
| Peak power of the array | @@KWP@@ kWp |
| Length of the circuit | @@LENGTH@@ m |

# General calculation methodology

The discharge current is taken at the lowest voltage of the bank and the controller current at the nominal one. The protection covers the larger of both with its margin, and the conductor must carry the protection and meet the voltage drop.

$$ I_d = \frac{P_{inv}}{\eta \cdot V_{min}} \qquad I_c = \frac{P_{pv}}{V_n} \cdot k $$

# Calculation

## Currents

| **Parameter** | **Value** |
|---|---|
| Discharge current | @@DISCHARGE@@ A |
| Charge controller current | @@CONTROLLER@@ A |

# Results

| **Parameter** | **Value** |
|---|---|
| Protection | @@PROTECTION@@ A |
| Conductor | @@SECTION@@ mm² (capacity @@AMPACITY@@ A): @@RESULT@@ |
| Voltage drop | @@DROP@@ % (limit @@LIMIT@@ %) |

# Conclusions

A protection of @@PROTECTION@@ A and a conductor of @@SECTION@@ mm² are adopted. The result is preliminary: the short circuit of the bank and the compatibility of the equipment are not calculated.

# References

- IEC 62548. *Photovoltaic (PV) arrays – Design requirements*.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Nominal / lowest voltage of the bank | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Inverter power | @@INVERTER_KW@@ kW |
| Peak power of the array | @@KWP@@ kWp |
| Length of the circuit | @@LENGTH@@ m |
