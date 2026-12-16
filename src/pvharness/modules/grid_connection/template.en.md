# Introduction

This report checks that the network at the point of connection accepts the power of the photovoltaic system: it calculates the short-circuit power of the network, the short-circuit ratio to the inverter power and the voltage rise caused by the export. The network data are given by the utility; the limits by the regulation or criterion stated.

# Design data

| Parameter | Value |
|------------|---------|
| Line voltage at the point of connection, $U$ | @@VOLTAGE@@ V |
| Rated power of the inverters, $P_n$ | @@RATED_KW@@ kW |
| Export power considered, $P$ | @@EXPORT_KW@@ kW (@@EXPORT_BASIS@@) |
| Short-circuit current of the network, $I_k$ | @@IK@@ kA |
| X/R ratio of the network | @@XR@@ |
| Source of the network data | @@NETWORK_SOURCE@@ |
| Operating power factor | @@PF@@, @@MODE@@ |
| Admissible voltage rise | @@RISE_LIMIT@@ % |
| Minimum short-circuit ratio | @@MIN_RATIO@@ |
| Source of the limits | @@LIMITS_SOURCE@@ |

# General calculation methodology

The network seen from the point of connection is represented by a source with its short-circuit impedance. Where:

- $S_k$: short-circuit power of the network, in MVA;
- $Z$, $R$, $X$: impedance, resistance and reactance of the network, in Ω;
- $\psi$: angle of the impedance, with $\tan\psi = X/R$;
- $Q$: reactive power of the inverters, negative when they absorb;
- $SCR$: short-circuit ratio.

$$
S_k = \sqrt{3} \, U \, I_k \qquad Z = \frac{U^2}{S_k} \qquad R = Z \cos\psi \qquad X = Z \sin\psi
$$

$$
SCR = \frac{S_k}{P_n} \qquad \Delta u = \frac{R \, P + X \, Q}{U^2} \cdot 100
$$

The voltage rise expression is the first-order steady-state approximation; the rise in the own feeder between the inverters and the point of connection is checked in PV-CR-02.

# Calculation

| Quantity | Value |
|------------|---------|
| Short-circuit power, $S_k$ | @@SK@@ MVA |
| Network resistance, $R$ | @@R@@ Ω |
| Network reactance, $X$ | @@X@@ Ω |
| Reactive power, $Q$ | @@Q@@ kvar |

# Results

| Check | Value | Limit |
|------------|---------|---------|
| Short-circuit ratio, $SCR$ | @@RATIO@@ | @@MIN_RATIO@@ |
| Voltage rise, $\Delta u$ | @@RISE@@ % | @@RISE_LIMIT@@ % |

# Conclusions

@@RISE_VERDICT@@ @@RATIO_VERDICT@@ The connection is subject to the approval of the utility, which may require further studies.

# References

- Network data given by the utility, as stated.
- Calculation report PV-CR-02 of this project.

# Annexes

## Annex A - Input information

The network data and the limits are project inputs, with their source.
