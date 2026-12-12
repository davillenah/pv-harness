Shading and geometric losses depend on the position of the Sun at each instant and on the location of the obstacles relative to the modules, so they cannot be estimated with a single factor.

## Purpose of the methodology

The methodology calculates, hour by hour and module by module, whether the Sun is visible from the array, and determines the energy of the direct component lost to shading and to the incidence angle.

## Sequence of the shading study

The calculation sequence adopted is the following:

![Calculation sequence for shading and geometric losses](./assets/shading_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Calculation sequence for shading and geometric losses.
:::

The position of the Sun is obtained with the solar geometry model of this report, and the shadow of each obstacle is checked by tracing the ray from the module towards the Sun.

## Variables of the shading study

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

## Formulation of the shading study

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
