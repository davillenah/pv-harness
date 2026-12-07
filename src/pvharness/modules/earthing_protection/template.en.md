# Introduction

@@CLAUSE_EARTH_INTRO@@

The purpose of this study is to define the earthing of the photovoltaic installation and its protection against indirect contact: the residual current devices, the earth electrode resistance of the exposed conductive parts and the checks that belong to the declared earthing arrangement.

# Design data

| **Parameter** | **Value** |
|---|---|
| Earthing arrangement | @@EARTHING@@ |
| Inverters | @@UNITS@@ |
| Rated residual operating current | @@RCD_MA@@ mA |
| Conventional touch voltage limit | @@TOUCH_V@@ V |

# General calculation methodology

The protection against indirect contact depends on the earthing arrangement: the arrangement determines which device disconnects the supply on a fault and which value of the earth electrode resistance or of the fault loop impedance must be verified.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $R_A$ | Earth electrode resistance of exposed conductive parts | Ω |
| $I_{\Delta n}$ | Rated residual operating current | A |
| $U_L$ | Conventional touch voltage limit | V |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
@@CLAUSE_STANDARDS@@

## Formulation

In the TT arrangement the earth electrode resistance of the exposed conductive parts must satisfy:

$$ R_A \leq \frac{U_L}{I_{\Delta n}} $$

The other arrangements do not use this criterion: the report states what must be verified instead.

# Calculation

## Residual current protection

@@CLAUSE_EARTH_RCD@@

## Earthing

@@CLAUSE_EARTH_FAULT@@

# Results

| **Parameter** | **Value** |
|---|---|
| Earthing arrangement | @@EARTHING@@ |
| Protection per inverter | @@CLAUSE_EARTH_DEVICE@@ |
| Maximum earth electrode resistance | @@RA_MAX@@ Ω |

# Conclusions

The @@EARTHING@@ arrangement is protected as described above. A licensed professional must verify the values on site before commissioning.

# References

@@CLAUSE_REFERENCES@@

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Earthing arrangement | @@EARTHING@@ |
| Rated residual operating current | @@RCD_MA@@ mA |
| Conventional touch voltage limit | @@TOUCH_V@@ V |

## Annex B - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $R_A$ | Earth electrode resistance | Ω |
| $I_{\Delta n}$ | Rated residual operating current | A |
| $U_L$ | Conventional touch voltage limit | V |
