# Introduction

This study calculates the loss by angle of incidence on the plane of the modules and records the loss by obstacles.

# Design data

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Coefficient $b_0$ | @@B0@@ |

# General calculation methodology

The ASHRAE model is applied to the direct irradiation of every hour of the mean day of each month, and the loss refers to the total irradiation on the plane.

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

# Calculation

## Obstacles

@@OBSTACLES@@

# Results

| **Parameter** | **Value** |
|---|---|
| Loss by angle of incidence | @@INCIDENCE_LOSS@@ % |

# Conclusions

The yearly loss by angle of incidence is **@@INCIDENCE_LOSS@@ %**. @@OBSTACLES@@

# References

- ASHRAE 93. Incidence angle modifier model.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Coefficient $b_0$ | @@B0@@ |
