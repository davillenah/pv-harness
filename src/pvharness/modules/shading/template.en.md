# Introduction

The purpose of this study is to quantify the energy losses caused by shadows on the array and by geometric reasons, that is, those that depend on the position of the Sun relative to the module plane and to the surrounding obstacles.

A photovoltaic module produces energy in proportion to the radiation it receives. When an object casts its shadow on part of the array, that part stops receiving the direct component of the radiation, and the power loss can be greater than the shaded area because the cells are connected in series. In addition, when the sun rays strike the glass at oblique angles a larger fraction is reflected, which is the incidence angle loss.

In this project the modules are installed in a single plane at a height of @@STRUCTURE_HEIGHT@@ m, so there is no mutual shading between rows and no usual ground-level obstacles. @@SITE_OBSERVATION@@

The final result of the study is the annual energy loss due to shading and incidence angle, and the minimum distance at which future obstacles must be located.

# Design data

The geometry of the array and the features of its immediate surroundings are summarized below. @@IMAGE_CONTENT@@

| **Parameter** | **Value** |
|---|---|
| Arrangement | @@MODULE_COUNT@@ modules along @@STRUCTURE_LENGTH@@ m, on the existing structure at a height of @@STRUCTURE_HEIGHT@@ m |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° (North towards East) |
| Row axis | Bearing @@ROW_BEARING@@° (perpendicular to the array azimuth) |
| Module | @@MODULE_SIZE_MM@@ mm, @@ORIENTATION_DETAIL@@ |
| Surroundings | Flat terrain; at a height of @@STRUCTURE_HEIGHT@@ m no trees cast shadows on the array |

![Aerial image of the installation area, with the existing structure and @@OBSTACLES_LOCATED@@](./assets/zona_de_implantacion.png){ width=80% }

::: {custom-style="Anexo"}
Figure 1. Aerial image of the installation area, with the existing structure and @@OBSTACLES_LOCATED@@.
:::

# General calculation methodology

Shading and geometric losses depend on the position of the Sun at each instant and on the location of the obstacles relative to the modules, so they cannot be estimated with a single factor.

## Purpose of the methodology

The methodology calculates, hour by hour and module by module, whether the Sun is visible from the array, and determines the energy of the direct component lost to shading and to the incidence angle.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence for shading and geometric losses](./assets/shading_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Calculation sequence for shading and geometric losses.
:::

The position of the Sun is obtained with the solar geometry model of report PV-CR-01, and the shadow of each obstacle is checked by tracing the ray from the module towards the Sun.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $\alpha_s$ | Solar elevation | ° |
| $A_s$ | Solar azimuth | ° |
| $\theta$ | Angle of incidence on the module | ° |
| $b_0$ | ASHRAE model coefficient | - |
| IAM | Incidence angle modifier | - |
| $h$ | Obstacle height above the modules | m |
| $d$ | Minimum shadow-free distance | m |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Solar geometry (Cooper, Klein) | Hourly position of the Sun |
| Ray tracing towards the Sun | Shadow of cylindrical obstacles |
| ASHRAE | Incidence angle loss |
| Liu and Jordan transposition | Direct and diffuse components on the plane |

Only the direct component is deducted on shaded modules, since the diffuse component remains.

## Formulation

### Row-to-row shading

With the modules installed in a single plane and no other rows in front, there is no row-to-row shading. The plane has a height difference of @@EDGE_RISE@@ m between its edges (@@CHORD@@ m · sin @@TILT@@°), with no objects in front.

### Obstacle shadows

@@OBSTACLES_IDENTIFIED@@, at approximately @@OBSTACLE_DISTANCES@@ m from the start of the structure. Their positions and diameters were measured on the image (scale taken from the @@STRUCTURE_LENGTH@@ m length of the structure, north up), and their height is unknown. For each hour of the mean day of each month the position of the Sun is determined and it is checked, module by module, whether the ray towards the Sun crosses the vertical cylinder that represents each @@OBSTACLE@@. If the module is shaded, its direct component is deducted; the diffuse component remains. The calculation is repeated for different heights of the @@OBSTACLE@@ top above the module plane.

### Incidence angle loss

The ASHRAE model is applied to the direct component:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) \qquad b_0 = @@B0@@ $$

### Minimum distance to obstacles

An obstacle of height $h$ above the module plane casts no shadow if it is at a distance

$$ d \geq \frac{h}{\tan \alpha_s} $$

where $\alpha_s$ is the solar elevation. At noon on the winter solstice it is @@WINTER_ELEVATION@@°.

## Scope of the methodology

This report quantifies the shading and incidence angle losses of the array. It does not include:

- the shadow cast on the ground;
- electrical mismatch losses under partial shading;
- the structural verification;
- the economic evaluation.

These analyses are developed in specific complementary reports.

# Calculation

## Shadows of @@OBSTACLES_LOCATED@@

| **Height of the @@OBSTACLE@@ top above the modules** | **Annual energy loss** | **Modules affected** |
|:---:|:---:|:---:|
@@ROWS_HEIGHTS@@

The most affected modules are the first ones at the @@SECTOR@@; the shadow occurs with a low Sun in the north during winter and at sunrise or sunset.

![Sun path at the solstices and equinox, and azimuth sectors occupied by @@OBSTACLES@@](./assets/sun_path.png){ width=60% }

::: {custom-style="Anexo"}
Figure 3. Sun path at the solstices and equinox, and azimuth sectors occupied by @@OBSTACLES@@.
:::

![Annual energy loss according to the height of the top of @@OBSTACLES@@ above the modules](./assets/loss_vs_height.png){ width=70% }

::: {custom-style="Anexo"}
Figure 4. Annual energy loss according to the height of the top of @@OBSTACLES@@ above the modules.
:::

> **Note.** The positions of @@OBSTACLES@@ were measured on the aerial image, with the scale taken from the length of the structure, and their height is unknown. Results are given for different assumed heights until the actual height is surveyed.

## Incidence angle loss

The annual loss is @@INCIDENCE_PCT@@ % of the incident energy.

## Minimum shadow-free distance

| **Obstacle height above the modules** | **Minimum distance (Sun at @@SUN_HIGH@@°)** | **Minimum distance (Sun at @@SUN_LOW@@°)** |
|:---:|:---:|:---:|
@@ROWS_DISTANCES@@

Any equipment or structure installed in the future (masts, luminaires, antennas) must be placed north of the modules beyond those distances, or below their plane.

# Results

| **Loss** | **Value** |
|---|---|
| Row-to-row shading | 0 % (single plane) |
| Shadow of @@OBSTACLE_PLURAL@@ (estimated height between @@HEIGHT_LOW@@ and @@HEIGHT_HIGH@@ m above the modules) | @@LOSS_LOW@@ % to @@LOSS_HIGH@@ % |
| Incidence angle loss | @@INCIDENCE_PCT@@ % |
| Horizon | No relevant obstructions, except @@OBSTACLES@@ |

![Summary of geometric and shading losses](./assets/loss_summary.png){ width=65% }

::: {custom-style="Anexo"}
Figure 5. Summary of geometric and shading losses.
:::

# Conclusions

The array has no module-to-module shading. The only obstructions identified are @@OBSTACLES_COUNTED@@, whose height is unknown: depending on it the annual energy loss ranges between @@LOSS_LOW@@ % and @@LOSS_HIGH@@ % (up to @@LOSS_WORST@@ % if the top were @@HEIGHT_WORST@@ m above the modules). The incidence angle loss is @@INCIDENCE_PCT@@ %.

It is recommended to survey the exact height and position of @@OBSTACLES@@. If they turn out to be higher than @@HEIGHT_REVIEW@@ m above the modules, the string design at the @@SECTOR@@ should be confirmed: @@AFFECTED_REVIEW@@ modules would be affected, up to module @@LAST_MODULE_REVIEW@@, and should belong to strings with the same degree of shading, or be given their own MPPT. The DC design (PV-CR-02, part I) must consider this condition when grouping the first modules at the @@SECTOR@@ into strings and MPPT inputs.

The results do not consider electrical mismatch effects under partial shading; the modules have bypass diodes that limit the loss to the shaded substrings.

# References

- IEC 61853-2. *Photovoltaic module performance testing and energy rating – Spectral responsivity, incidence angle and module operating temperature measurements*.
- Duffie, J. A. and Beckman, W. A. *Solar Engineering of Thermal Processes*.
- ASHRAE 93-77. *Methods of Testing to Determine the Thermal Performance of Solar Collectors* (incidence angle model).

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Arrangement | Single row of @@MODULE_COUNT@@ modules, @@STRUCTURE_LENGTH@@ m |
| Mounting height | @@STRUCTURE_HEIGHT@@ m above floor level |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° from North towards East |
| Obstacles identified | @@OBSTACLES_SUMMARY@@ |
| Incidence model | ASHRAE, b₀ = @@B0_PLAIN@@ |
| Incidence angle loss | @@INCIDENCE_PCT@@ % |

## Annex B - Graphical evidence

### Site

![Aerial image of the installation area, with the existing structure and @@OBSTACLES_LOCATED@@](./assets/zona_de_implantacion.png)

### Shadows and losses

![Sun path at the solstices and equinox, and azimuth sectors occupied by @@OBSTACLES@@](./assets/sun_path.png)

![Sun path seen from the generator (zenith at the centre, horizon at the rim, North up) and sectors of the sky hidden by @@OBSTACLES@@ up to the elevation of their top at the design height](./assets/horizon_polar.png)

![Annual energy loss according to the height of the top of @@OBSTACLES@@ above the modules](./assets/loss_vs_height.png)

![Summary of geometric and shading losses](./assets/loss_summary.png)

### Calculation diagrams

![Calculation sequence for shading and geometric losses](./assets/shading_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $\alpha_s$ | Solar elevation | ° |
| $A_s$ | Solar azimuth | ° |
| $\theta$ | Angle of incidence on the module | ° |
| $b_0$ | ASHRAE model coefficient | - |
| IAM | Incidence angle modifier | - |
| $h$ | Obstacle height above the modules | m |
| $d$ | Minimum shadow-free distance | m |
