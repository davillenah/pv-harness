# Introduction

The purpose of this study is to quantify the solar irradiation lost to shading on the photovoltaic array using the Wallace method, described in Annex C of the Solar Resource Guide of the Argentine Under-secretariat of Renewable Energy and Energy Efficiency. It is developed as an alternative to report FV-MC-05, which solves the same problem by ray tracing, in order to compare both procedures.

The Wallace method compares the profile of the surrounding obstacles, expressed in azimuth and elevation coordinates, with a sun path chart that divides the annual path of the Sun into cells. Each cell has a percentage of the annual global irradiation of the plane, which depends on its tilt and orientation and is lost when an obstacle covers the cell. The total loss is the sum of the contributions of the covered cells, weighted by the covered fraction.

@@OBSTRUCTION@@ As the array is @@LENGTH@@ m long, the obstacle profile changes from one end to the other, so the method is applied by groups of modules and not from a single point.

The final result of the study is the annual shading loss of the array according to the Wallace method.

# Design data

The site and collector plane data are those of the previous reports. @@SURVEY_NOTE@@

![Aerial image of the installation area](./assets/zona_de_implantacion.png){ width=75% }

::: {custom-style="Anexo"}
Figure 1. Aerial image of the installation area.
:::

@@TABLE_DATA@@

@@NOTE@@

# General calculation methodology

The energy an array loses to shading depends not only on the shaded area but on the time of the year and of the day when the shadow appears. The Wallace method solves this dependence with a chart that distributes the annual path of the Sun into cells of known weight.

## Purpose of the methodology

The methodology determines the percentage of the annual global irradiation that the surface loses because of the surrounding obstacles.

## General sequence

The calculation sequence adopted is the following:

![Sequence of the Wallace method for calculating shading losses](./assets/w_wallace_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Sequence of the Wallace method for calculating shading losses.
:::

Each stage uses the results of the previous one: the obstacle profile is superimposed on the chart, the covered fraction of each cell is weighted with the reference table and the sum of the contributions gives the total loss.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $\gamma_P$ | Azimuth of the obstacle point (East positive) | ° |
| $\alpha_P$ | Elevation of the obstacle point | ° |
| $\psi_C$ | Correction between the coordinate system and the cardinal one | ° |
| $f_{ij}$ | Covered fraction of the cell (0, 0.25, 0.5, 0.75 or 1) | - |
| $T_{ij}$ | Percentage of annual irradiation of the cell | % |
| $P$ | Annual shading loss | % |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Wallace (2017), Annex C of the Solar Resource Guide | Sun path chart and reference tables |
| Cartesian to spherical conversion | Obstacle profile in azimuth and elevation |
| Cells A–D × 1–14 | Annual distribution of the solar path |
| Fill factor in quarters | Covered cell fraction |

## Formulation

The coordinates of an obstacle point, relative to an origin located at the module, are converted to azimuth and elevation with

$$ \gamma_P = 90^\circ - \tan^{-1}\left(\frac{y}{x}\right) + \psi_C \qquad \alpha_P = \tan^{-1}\left(\frac{z}{\sqrt{x^2 + y^2}}\right) $$

For each cell of the chart the covered fraction $f_{ij}$ is calculated and the total loss is

$$ P = \sum_{i,j} f_{ij} \cdot T_{ij} $$

## Scope of the methodology

This report determines the shading loss of the array with the Wallace method.

The following analyses are not included:

- the calculation of incidence angle losses;
- electrical mismatch losses under partial shading;
- the selection of modules and inverters;
- the economic evaluation.

# Calculation

## Obstacle profile

@@PROFILE_NOTE@@

## Sun path chart

@@ABACUS@@

![Sun path chart with the obstacle profile seen from the first module](./assets/w_profile_chart.png){ width=85% }

::: {custom-style="Anexo"}
Figure 3. Sun path chart with the obstacle profile seen from the first module.
:::

@@ABACUS_COMMENT@@

## Reference table

@@TABLE_INTRO@@

@@TABLE_REFERENCE@@

## Losses by module group

@@GROUP_COMMENT@@

@@TABLE_GROUPS@@

![Shading loss according to the position along the array (Wallace method)](./assets/w_loss_by_group.png){ width=75% }

::: {custom-style="Anexo"}
Figure 4. Shading loss according to the position along the array (Wallace method).
:::

## Array loss

The array loss is the average of the group losses, weighted by their number of modules.

@@TABLE_HEIGHTS@@

<!--
## Verification of the procedure

@@VALIDATION@@
-->

<!--
# Comparison with report FV-MC-05

Report FV-MC-05 calculates the loss by ray tracing on the hourly radiation components of the mean day of each month and deducts only the direct component. The Wallace method works on global irradiation and distributes the year into cells. The results, for the same @@OBSTACLE@@ heights, are:

@@TABLE_COMPARISON@@

![Comparison between ray tracing (FV-MC-05) and the Wallace method (FV-MC-05-W)](./assets/w_method_comparison.png){ width=70% }

::: {custom-style="Anexo"}
Figure 5. Comparison between ray tracing (FV-MC-05) and the Wallace method (FV-MC-05-W).
:::

@@COMPARISON_COMMENT@@

- Wallace deducts all the global irradiation of the covered cell, including the diffuse component, which actually reaches the surface even with the Sun hidden; ray tracing deducts only the direct component.
- Fractions are rounded to quarters of a cell, so a light shadow on a cell counts as 25 % of its weight.
- @@TABLE_DIFFERENCE@@
- The cells represent the year by declination bands and not by mean days.
-->

# Results

@@TABLE_RESULTS@@

# Conclusions

@@CONCLUSION@@

<!--
The method is more conservative than the ray tracing of report FV-MC-05, because it considers global irradiation and not only the direct component. Both methods agree on the essentials: the loss is concentrated on the first modules and its magnitude depends on the height of @@OBSTACLES@@, which must be surveyed.

As a criterion of use, the Wallace method is suitable as an upper bound of the loss and because it is the procedure published by the Under-secretariat of Renewable Energy, while ray tracing estimates the actual energy loss better by separating the components. The choice between them is left to the designer.
-->

# References

- Wallace, C. (2017). *Cálculo y elaboración de los discos de irradiación solar para todas las provincias de la República Argentina*. Master's thesis in Renewable Energy.
- Under-secretariat of Renewable Energy and Energy Efficiency. *Solar Resource Guide*, Annex C: Calculation of solar irradiation losses due to shading (Annexes C1 and C2).
- Duffie, J. A., and Beckman, W. A. (2013). *Solar Engineering of Thermal Processes*.

# Annexes

## Annex A - Input information

@@TABLE_INPUT@@

## Annex B - Graphical evidence

### Site

![Aerial image of the installation area](./assets/zona_de_implantacion.png)

### Chart and obstacle profile

![Sun path chart with the obstacle profile seen from the first module](./assets/w_profile_chart.png)

### Results

![Shading loss according to the position along the array (Wallace method)](./assets/w_loss_by_group.png)

### Calculation diagrams

![Sequence of the Wallace method for calculating shading losses](./assets/w_wallace_sequence.png)

## Annex C - Variable traceability

| Variable | Description | Unit |
|---|---|---|
| $\gamma_P$ | Point azimuth | ° |
| $\alpha_P$ | Point elevation | ° |
| $\psi_C$ | Coordinate correction | ° |
| $f_{ij}$ | Covered cell fraction | - |
| $T_{ij}$ | Annual weight of the cell | % |
| $P$ | Annual shading loss | % |
