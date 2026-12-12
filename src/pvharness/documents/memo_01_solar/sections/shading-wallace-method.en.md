The energy an array loses to shading depends not only on the shaded area but on the time of the year and of the day when the shadow appears. The Wallace method solves this dependence with a chart that distributes the annual path of the Sun into cells of known weight.

## Purpose of the methodology

The methodology determines the percentage of the annual global irradiation that the surface loses because of the surrounding obstacles.

## Sequence of the sunpath chart

The calculation sequence adopted is the following:

![Sequence of the Wallace method for calculating shading losses](./assets/w_wallace_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 2. Sequence of the Wallace method for calculating shading losses.
:::

Each stage uses the results of the previous one: the obstacle profile is superimposed on the chart, the covered fraction of each cell is weighted with the reference table and the sum of the contributions gives the total loss.

## Variables of the sunpath chart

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

## Formulation of the sunpath chart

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
