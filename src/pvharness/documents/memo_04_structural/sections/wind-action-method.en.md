The wind action on a low-tilt photovoltaic installation is determined from the velocity pressure at roof height and from pressure coefficients that depend on the geometry and on the zone of the array.

## Purpose of the methodology

The methodology applies the CIRSOC 102-25 regulation (articles 2.4.3 and 5.5) to determine the net design pressures on the array, treated as a monoslope free roof.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the wind action](./assets/wind_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the wind action.
:::

The velocity pressure is combined with the pressure coefficients to obtain the pressures by zone, from which the global resultants and the support reactions are derived.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $V$ | Basic wind speed | m/s |
| $K_z$ | Velocity pressure exposure coefficient | - |
| $K_{zt}$ | Topographic factor | - |
| $K_d$ | Directionality factor | - |
| $K_e$ | Ground elevation factor | - |
| $q_h$ | Velocity pressure at roof height | N/m² |
| $G$ | Gust effect factor | - |
| $C_{N}$ | Net pressure coefficient | - |
| $p$ | Net design pressure | kPa |
| $\theta$ | Array tilt | ° |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| CIRSOC 102-25, equation 1.13-1 | Velocity pressure |
| CIRSOC 102-25, Figure 2.4-4 | Main wind force resisting system: global coefficients |
| CIRSOC 102-25, Figure 5.5-1 | Components and cladding: local coefficients |
| Clear and obstructed wind flow | Envelope of pressures and suctions |
| CIRSOC 102-25, Table 2.4-1 | Friction forces |

The net pressure is the product of the velocity pressure, the gust factor and the net pressure coefficient of each zone.

## Formulation

### Velocity pressure

$$ q_h = 0.613 \cdot K_z \cdot K_{zt} \cdot K_d \cdot K_e \cdot V^2 \quad [N/m^2] $$

$$ q_h = 0.613 \cdot @@KZ@@ \cdot @@TOPOGRAPHY_FACTOR@@ \cdot @@DIRECTIONALITY_FACTOR@@ \cdot @@ALTITUDE_FACTOR@@ \cdot @@BASIC_SPEED_SHORT@@^2 = @@QH@@\;N/m^2 = @@QH_KPA@@\;kPa $$

### Net pressure on the array

The CIRSOC 102 regulation has no specific procedure for photovoltaic arrays. Since the array is a single inclined plane with free flow under it, it is treated as a **monoslope free roof**, whose net pressure coefficients already include the combined effect of the upper and lower faces:

$$ p = q_h \cdot G \cdot C_{N} \quad [N/m^2] $$

$C_{N} > 0$ is a downward pressure and $C_{N} < 0$ a suction (uplift). The coefficients depend on the blockage under the plane:

- clear wind flow: blockage of 50 % or less;
- obstructed wind flow: blockage above 50 %.

@@UNDER_STRUCTURE_USE@@, so the envelope of both conditions is adopted. The **global** coefficients (Figure 2.4-4, winds at 0° and 180°, cases A and B, mean of the windward and leeward halves) are used for the structures that support the array. The **local** ones (Figure 5.5-1) are used for modules, rails and clamps, with a zone width $a = @@ZONE_WIDTH@@$ m: zone A is zone 1 of the figure for the area of a module, zone B zones 2 and 3 for the area of a module, and zone C zone 3 for the area of a clamp.

## Range of validity

Figures 2.4-4 and 5.5-1 are valid for $@@RATIO_LOW@@ \leq h/L \leq @@RATIO_HIGH@@$. @@RANGE_NOTE@@

![Section of the array with the wind action](./assets/wind_section.png){ width=65% }

::: {custom-style="Anexo"}
Figure 2. Section of the array with the wind action.
:::

## Scope of the methodology

This report determines the wind actions on the array and the loads it transmits to the structure. It does not include:

- the verification of the existing structure;
- the design of the foundations;
- the seismic analysis;
- the fatigue verification.

These analyses are developed in specific complementary reports.
