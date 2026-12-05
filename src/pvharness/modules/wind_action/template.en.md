# Introduction

The purpose of this study is to determine the wind action on the photovoltaic array and to give the structural engineer in charge of the existing structure the loads it must resist, together with criteria for fixing the modules.

The array is installed at a height of @@STRUCTURE_HEIGHT@@ m, on an open structure @@STRUCTURE_LENGTH@@ m long, with modules at a low tilt. Under these conditions wind acts both as pressure and as suction, and suction, which tends to lift the modules, is usually the governing action. Its magnitude is not uniform: it grows at the edges and corners of the array, where the air flow separates and creates local pressure peaks.

The verification of the existing support structure and of its foundations is not part of this report. The wind action on the array must be calculated here, since it is a direct consequence of the projected installation and conditions the choice of module and of its fixing system.

The final result of the study is the design pressures by zone, the global resultants, the support reactions and the recommendations for fixing and anchoring.

# Design data

The wind parameters are taken from the CIRSOC 102-2005 regulation for the site, and the array geometry comes from the previous reports.

## Array geometry

| **Parameter** | **Value** |
|---|---|
| Array length | @@STRUCTURE_LENGTH@@ m (@@MODULE_COUNT@@ modules in one row) |
| Module arrangement | @@ORIENTATION_DETAIL@@ |
| Plane width along the slope ($W$) | @@CHORD@@ m |
| Projected width in plan | @@PROJECTED_WIDTH@@ m |
| Tilt ($\theta$) | @@TILT@@° towards azimuth @@AZIMUTH@@° (FV-MC-01) |
| Module overhang beyond the structure | @@OVERHANG@@ m per side |
| Structure height | @@STRUCTURE_HEIGHT@@ m (adopted mean height of the module plane: @@MEAN_HEIGHT@@ m) |
| Total module area | @@TOTAL_AREA@@ m² |
| Module weight (@@MODULE_MODEL@@) | @@MODULE_WEIGHT@@ kg |
| Total self-weight (modules + rails and clamps) | @@DEAD_KPA@@ kPa = @@DEAD_KN@@ kN |

## Wind parameters (CIRSOC 102-2005)

| **Parameter** | **Value** | **Reference** |
|---|---|---|
| Basic wind speed ($V$) | @@BASIC_SPEED@@ m/s | @@SPEED_SOURCE@@ |
| Exposure category | @@EXPOSURE@@ | @@EXPOSURE_SOURCE@@ |
| Exposure coefficient ($K_z$) | @@KZ@@ | Table 5, case 1, interpolated at $z = @@MEAN_HEIGHT@@$ m |
| Topographic factor ($K_{zt}$) | @@TOPOGRAPHY_FACTOR@@ | @@TOPOGRAPHY_SOURCE@@ |
| Directionality factor ($K_d$) | @@DIRECTIONALITY_FACTOR@@ | Table 6 |
| Importance factor ($I$) | @@IMPORTANCE_FACTOR@@ | Table 1, Category II <!-- to be verified with the client according to Table A-1 --> |
| Gust effect factor ($G$) | @@GUST_FACTOR@@ | Annex I, art. I.1 |

@@SPEED_NOTE@@

# General calculation methodology

The wind action on a low-tilt photovoltaic installation is determined from the velocity pressure at roof height and from pressure coefficients that depend on the geometry and on the zone of the array.

## Purpose of the methodology

The methodology applies chapter 5 and Annex I of the CIRSOC 102-2005 regulation to determine the net design pressures on the array, treated as a monoslope free roof.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the wind action](./assets/secuencia_viento.png){ width=100% }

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
| $I$ | Importance factor | - |
| $q_h$ | Velocity pressure at roof height | N/m² |
| $G$ | Gust effect factor | - |
| $C_{N}$ | Net pressure coefficient | - |
| $p$ | Net design pressure | kPa |
| $\theta$ | Array tilt | ° |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| CIRSOC 102-2005, chapter 5 | Velocity pressure |
| CIRSOC 102-2005, Annex I | Monoslope free roofs |
| Blockage envelope ζ | Maximum and minimum pressures |
| Table I.4 | Friction forces |

The net pressure is the product of the velocity pressure, the gust factor and the net pressure coefficient of each zone.

## Formulation

### Velocity pressure

$$ q_h = 0.613 \cdot K_z \cdot K_{zt} \cdot K_d \cdot V^2 \cdot I \quad [N/m^2] $$

$$ q_h = 0.613 \cdot @@KZ@@ \cdot @@TOPOGRAPHY_FACTOR@@ \cdot @@DIRECTIONALITY_FACTOR@@ \cdot @@BASIC_SPEED_SHORT@@^2 \cdot @@IMPORTANCE_FACTOR@@ = @@QH@@\;N/m^2 = @@QH_KPA@@\;kPa $$

### Net pressure on the array

The CIRSOC 102 regulation has no specific procedure for photovoltaic arrays. Since the array is a single inclined plane with free flow under it, it is treated as a **monoslope free roof** (Annex I, Table I.1), whose net pressure coefficients already include the combined effect of the upper and lower faces:

$$ p = q_h \cdot G \cdot C_{pn} \quad [N/m^2] $$

$C_{pn} > 0$ is a downward pressure and $C_{pn} < 0$ a suction (uplift). The coefficients depend on the degree of blockage $\zeta$ under the plane:

- $\zeta = 0$: no obstructions under the modules;
- $\zeta = 1$: fully blocked up to the leeward eave.

@@UNDER_STRUCTURE_USE@@, so the most unfavourable suction between $\zeta = 0$ and $\zeta = 1$ is adopted as the envelope. The **global** coefficients are used for the structures that support the array; the **local** ones (zones A, B and C of Figure I.1) for rails, clamps and modules.

![Section of the array with the wind action](./assets/seccion_viento.png){ width=65% }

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

# Calculation

## Coefficients and pressures for $\theta = @@TILT@@^\circ$

| **Zone** | **$C_{pn}$ max.** | **$C_{pn}$ min. ($\zeta=0$)** | **$C_{pn}$ min. ($\zeta=1$)** | **$p$ downward [kPa]** | **$p$ envelope suction [kPa]** |
|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_ZONES@@

Velocity pressure: $q_h \cdot G = @@QH_G@@$ kPa. For the suction of zone A, $\zeta = 0$ ($C_{pn} = @@COEF_A@@$) is adopted as it is the envelope. Zones B and C affect the edges of the array (perimeter strips and end modules).

![Net design pressures by zone of the array](./assets/presiones_zonas.png){ width=80% }

::: {custom-style="Anexo"}
Figure 3. Net design pressures by zone of the array.
:::

Suction grows from the interior of the array towards the edges. In the edge zone it reaches @@SUCTION_EDGE@@ kPa, against @@SUCTION_INTERIOR@@ kPa in the interior.

# Results

## Resultants for the structural engineer

Global loads on the complete array (area @@TOTAL_AREA_ROUNDED@@ m²):

| **Item** | **Value** |
|---|---|
| Self-weight (D) | @@DEAD_KN@@ kN (@@DEAD_LINE@@ kN/m of structure) |
| Downward wind (W↓), global | @@DOWN_KN@@ kN (@@DOWN_LINE@@ kN/m) |
| Suction wind (W↑), global, $\zeta=1$ | @@UPLIFT_KN@@ kN (@@UPLIFT_LINE@@ kN/m) |
| Suction wind (W↑), global, $\zeta=0$ | @@UPLIFT_OPEN_KN@@ kN |
| Horizontal component from normal pressure (most unfavourable case) | @@HORIZONTAL_KN@@ kN |
| Friction thrust ($C_f = @@FRICTION_COEF@@$, Table I.4) | @@FRICTION_KN@@ kN |
| Position of the resultant | $@@CENTER_FRACTION@@\,W = @@CENTER_M@@$ m from the windward edge (Annex I, art. I.4) |
| Eccentricity from the structure axis | @@ECCENTRICITY@@ m |
| Overturning moment from suction | @@OVERTURNING@@ kN·m per metre of structure |

The global suction (W↑ = @@UPLIFT_KN@@ kN) is compared with the self-weight (@@DEAD_KN@@ kN): the array together with its supports **works in net tension** under wind, and the fixing to the existing structure must balance the difference. The structural engineer must combine these loads with the combinations of the CIRSOC 301 regulation (for example, $1.2D + 1.6W$ and $0.9D + 1.6W_{\uparrow}$); the pressures given here are service values, not factored.

![Global wind uplift against the self-weight of the array](./assets/levantamiento_vs_peso.png){ width=65% }

::: {custom-style="Anexo"}
Figure 4. Global wind uplift against the self-weight of the array.
:::

> **Note.** The self-weight of the array balances only a fraction of the wind uplift. The difference must be resisted by the anchorage to the existing structure, whose verification is the responsibility of the structural engineer.

## Support reactions

Each module row rests on two continuous rails parallel to the structure axis, located at 1/4 of the module length from each end (the usual clamping zone of manufacturers, ≈ @@RAIL_INSET@@ m from the edge). Each rail has a tributary width of @@TRIBUTARY@@ m. The **service reactions per rail and per support** are shown for different spacings $s$ of the transverse beams of the existing structure (continuity @@CONTINUITY@@):

| **$s$ [m]** | **Interior suction (zone A) [kN]** | **Edge suction (zone C) [kN]** | **Interior pressure [kN]** | **Edge pressure (zone B) [kN]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_REACTIONS@@

The rails are located at ±@@RAIL_HALF_SPACING@@ m from the structure axis, against ±@@HALF_STRUCTURE_WIDTH@@ m available; the part of the modules beyond the rails (@@RAIL_INSET@@ m, equal to 1/4 of their length) is cantilevered, reaching @@OVERHANG@@ m past the edge of the structure.

## Verification against the module capacity

This is the verification deferred in report FV-MC-02. The adopted module (@@MODULE_MODEL@@) reports a rear test load of @@REAR_TEST_PA@@ Pa and a front one of @@FRONT_TEST_PA@@ Pa. According to IEC 61215, with a safety factor of @@SAFETY_FACTOR@@, they are equivalent to design loads of @@REAR_DESIGN_PA@@ Pa and @@FRONT_DESIGN_PA@@ Pa, with clamping in the zone at 1/4 of the length. This interpretation must be confirmed with the manufacturer datasheet.

| **Condition** | **Service pressure [kPa]** | **Design capacity [kPa]** | **Result** |
|---|---|---|---|
@@ROWS_CHECK@@

@@VERDICT_TEXT@@

![Design suction by zone against the rear design capacity of the module](./assets/capacidad_vs_succion.png){ width=75% }

::: {custom-style="Anexo"}
Figure 5. Design suction by zone against the rear design capacity of the module.
:::

## Sensitivity to tilt

| **$\theta$ [°]** | **Global suction [kPa]** | **Global pressure [kPa]** | **Max. local suction [kPa]** | **Max. local pressure [kPa]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_TILT@@

Wind loads grow with tilt. @@TILT_DECISION@@

## Sensitivity to the exposure category

| **Exposure** | **$q_h$ [kN/m²]** |
|:---:|:---:|
@@ROWS_EXPOSURE@@

Category @@EXPOSURE@@ is adopted because the property has large open areas (see site).

# Recommendations for supports, anchors and fixings

## Recommended scheme

| **Element** | **Recommendation** |
|---|---|
| Rails | Two continuous rails per module row, of 6005-T6 aluminium (section ≥ 40 × 80 mm) or hot-dip galvanized steel, located at 1/4 of the module length. Span between supports ≤ 2.3 m (2 modules) |
| Support on the structure | On the existing transverse beams, with **beam clamps** or galvanized U-bolts, **without welding or drilling** the existing structure; the spacing and capacity of each support are defined by the structural engineer |
| If drilling is authorized | M12 class 8.8 hot-dip galvanized bolts, with washers and lock nuts (or lock washers) |
| Module clamps | 4 clamps per module (2 per long side), in the zone at 1/4 of the length; anodized aluminium middle and end clamps, A2-70/A4-70 stainless steel hardware; tightening torque according to the module manufacturer |
| Galvanic corrosion | Dielectric spacers (EPDM) between aluminium and galvanized steel; do not mix zinc-plated hardware with aluminium clamps |
| Anti-loosening | Nylon insert lock nut or lock washers, and torque marking with indicator paint |
| Expansion | Expansion joints in the rails every 12–15 m (aluminium expansion ≈ 1.4 mm/m for ΔT = 60 K); the existing @@STRUCTURE_LENGTH@@ m structure may require its own joints |
| Secondary retention | Because of the @@STRUCTURE_HEIGHT@@ m height over a circulation area, provide secondary retention (stainless steel clips or bands) on the perimeter and end modules |
| Earthing | Electrical continuity of the rails with jumpers at the joints and connection to the earth grid |
| Cabling | Metal tray or UV clips under the modules, preventing the cables from acting as sails; @@EXISTING_CABLING@@ |

## Mounting and maintenance criteria

- Edge modules (first and last of the row and perimeter strip) are clamped with the manufacturer high-load scheme.
- Retighten all hardware at 30 and 90 days, then annually; visual inspection after any storm with gusts above 25 m/s.
- The supports are sized for suction (net tension), not for self-weight.
- No fixing component may rely on friction or on the self-weight of the module.

# Conclusions

The design velocity pressure is $q_h = @@QH_KPA_SHORT@@$ kPa. With $\theta = @@TILT@@^\circ$ the envelope suction reaches @@SUCTION_EDGE@@ kPa at the edges, @@SUCTION_INTERIOR@@ kPa in the interior and @@SUCTION_GLOBAL@@ kPa as a global value; the total suction on the array is @@UPLIFT_KN@@ kN and its self-weight @@DEAD_KN@@ kN.

The fixings and the existing structure must resist net tension. @@CONCLUSION_TEXT@@

Points to resolve:

- confirm the basic wind speed for the site on the map of Figure 1 A and the importance category with the client;
- confirm the weight and mechanical capacity of the module with the manufacturer;
- verification of the structure, its foundation and the supports by the structural engineer;
- consider a wind tunnel test or CFD simulation if the result of the verification justifies it.

# References

- CIRSOC 102-2005 regulation. *Reglamento Argentino de Acción del Viento sobre las Construcciones*. INTI-CIRSOC. Chapter 5, Tables 1, 5 and 6, Figure 1 B and Annex I.
- CIRSOC 301 regulation. *Steel structures for buildings*.
- IEC 61215. *Terrestrial photovoltaic (PV) modules – Design qualification and type approval*.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Basic wind speed | @@BASIC_SPEED_SHORT@@ m/s |
| Exposure / importance factor | @@EXPOSURE@@ / @@IMPORTANCE_FACTOR@@ |
| Roof height | @@MEAN_HEIGHT@@ m |
| Tilt | @@TILT@@° |
| Array area | @@TOTAL_AREA@@ m² |
| Self-weight | @@DEAD_KN@@ kN |
| Global uplift | @@UPLIFT_KN@@ kN |

## Annex B - Graphical evidence

### Pressures and forces

![Zone pressures](./assets/presiones_zonas.png)

![Uplift against weight](./assets/levantamiento_vs_peso.png)

![Capacity against suction](./assets/capacidad_vs_succion.png)

### Action diagram

![Wind section](./assets/seccion_viento.png)

### Calculation diagrams

![Wind sequence](./assets/secuencia_viento.png)

## Anexo C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $V$ | Basic wind speed | m/s |
| $K_z$ | Exposure coefficient | - |
| $q_h$ | Velocity pressure | N/m² |
| $G$ | Gust factor | - |
| $p$ | Net design pressure | kPa |
| $\theta$ | Array tilt | ° |
