# Introduction

This study quantifies the direct irradiation the generator loses because every row of modules shades the one behind it.

# Design data

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Rows | @@ROWS@@ |
| Row pitch | @@PITCH@@ m |
| Projected depth of a row | @@DEPTH@@ m |
| Slope length of a row | @@SLOPE@@ m |

# General calculation methodology

Long parallel rows on a horizontal surface are considered, one module in depth. For the mean day of every month, the part of the slope of a row that lies in the shadow of the row in front is found hour by hour from the profile angle of the sun, and the direct irradiation of that part is deducted. The front row is never shaded.

# Calculation

## Monthly loss

@@TABLE_MONTHS@@

# Results

The yearly loss of the field is **@@ANNUAL_LOSS@@ %** of the irradiation on the plane of the modules.

# Conclusions

The yearly loss to direct shade between rows is @@ANNUAL_LOSS@@ %. The production study deducts it.

The calculation is geometric. It does not include the electrical effect of partial shade, the diffuse irradiation hidden by the rows, sloping ground or surrounding obstacles.

# References

- Solar resource study and layout study of the project.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Rows / pitch | @@ROWS@@ / @@PITCH@@ m |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° |
