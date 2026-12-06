# Introduction

This report determines the geometry of horizontal single-axis solar trackers: the pitch between rows, the ground coverage ratio, the modules per tracker, the field that fits in the available land and the rotation angle through the design days.

It does not calculate the energy produced, the wind loads or the foundation: those verifications belong to their own reports and to the tracker manufacturer.

# Design data

| Parameter | Value |
|---|---|
| Site latitude | @@LATITUDE@@° |
| Axis azimuth (from north) | @@AXIS_AZIMUTH@@° |
| Axis tilt | @@AXIS_TILT@@° |
| Ground slope across the axis | @@CROSS_SLOPE@@° |
| Maximum rotation to each side | @@MAX_ROTATION@@° |
| Module orientation | @@ORIENTATION@@ |
| Modules across the row | @@MODULES_ACROSS@@ |
| Gap between modules | @@MODULE_GAP_MM@@ mm |
| Tracker length | @@TRACKER_LENGTH@@ m |
| Clearance at each end | @@END_CLEARANCE@@ m |
| Gap for the drive | @@DRIVE_GAP@@ m |
| Gap between trackers in a line | @@TRACKER_GAP@@ m |
| Available land length | @@AVAILABLE_LENGTH@@ m |
| Available land width | @@AVAILABLE_WIDTH@@ m |

@@BACKTRACKING_CLAUSE@@

@@STOW_CLAUSE@@

@@WIND_CLAUSE@@

# General calculation methodology

## Variables used

| Symbol | Description | Unit |
|---|---|---|
| $W$ | Collector width across the axis | m |
| $p$ | Pitch between axes | m |
| $GCR$ | Ground coverage ratio | - |
| $\theta_z$, $\gamma_s$ | Solar zenith and azimuth | ° |
| $\gamma_a$ | Axis azimuth | ° |
| $R$, $R_{bt}$ | Ideal rotation and rotation with backtracking | ° |

# Calculation

The ground is flat and the axis horizontal. The ground coverage ratio is the collector width over the pitch between axes:

$$ GCR = \frac{W}{p} $$

The rotation that points the module at the sun, positive clockwise seen from the end of the axis (with an axis azimuth of 180° a positive rotation faces west), is the one of Marion and Dobos (NREL/TP-6A20-58891):

$$ R = \tan^{-1}\left[\tan\theta_z \, \sin(\gamma_s - \gamma_a)\right] $$

where $\theta_z$ is the solar zenith, $\gamma_s$ the solar azimuth and $\gamma_a$ the axis azimuth. With backtracking, when $\cos R < GCR$ the rotation is reduced to:

$$ R_{bt} = R - \mathrm{sgn}(R)\,\cos^{-1}\left(\frac{\cos R}{GCR}\right) $$

following the implementation of Anderson and Mikofski (NREL/TP-5K00-76626). The applied rotation is limited to $\pm @@MAX_ROTATION@@$°.

# Results

## Field geometry

| Result | Value |
|---|---|
| Collector width $W$ | @@COLLECTOR_WIDTH@@ m |
| Pitch between axes $p$ | @@PITCH@@ m |
| Ground coverage ratio GCR | @@GCR@@ |
| Modules per tracker row | @@MODULES_PER_ROW@@ |
| Modules per tracker | @@MODULES_PER_TRACKER@@ |
| Trackers per line | @@TRACKERS_PER_LINE@@ |
| Tracker lines | @@LINES@@ |
| Modules in the field | @@MODULE_COUNT@@ |
| Installed power [kWp] (modules of @@MODULE_POWER@@ Wp) | @@DC_POWER@@ |

## Rotation on the design days

| Day | Declination [°] | Solar hour from noon [h] | Ideal rotation [°] | Applied rotation [°] | Surface tilt [°] | Row shade [%] | Backtracking | Limited |
|---|---:|---:|---:|---:|---:|---:|---|---|
@@ROWS_ROTATION@@

## Irradiation on the tracker

Mean daily irradiation of each month on the reference plane of the project and on the tracker, with the same isotropic transposition model:

| Month | Reference plane [kWh/m²·day] | Tracker [kWh/m²·day] | Difference [%] |
|---|---:|---:|---:|
@@ROWS_IRRADIATION@@

The yearly irradiation on the tracker differs by @@GAIN_PCT@@ % from that of the reference plane. It is irradiation on the surface: it includes neither residual diffuse shade nor reflection losses.

# Conclusions

The tracker field admits @@MODULE_COUNT@@ modules, @@DC_POWER@@ kWp, with a pitch of @@PITCH@@ m (GCR @@GCR@@). The wind loads, the stow position and the foundation must be verified with the tracker manufacturer and a licensed engineer before any purchase or construction decision.

# References

- Marion, W. and Dobos, A. Rotation Angle for the Optimum Tracking of One-Axis Trackers. NREL/TP-6A20-58891.
- Anderson, K. and Mikofski, M. Slope-Aware Backtracking for Single-Axis Trackers. NREL/TP-5K00-76626.
- IEC 62817 - Photovoltaic systems - Design qualification of solar trackers.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Latitude | @@LATITUDE@@° |
| Axis azimuth | @@AXIS_AZIMUTH@@° |
| Maximum rotation | @@MAX_ROTATION@@° |
| Ground coverage ratio | @@GCR@@ |

## Annex B - Graphic evidence

![Tracker rotation](./assets/tracker_rotation.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Applied rotation of the tracker on the design days.
:::
