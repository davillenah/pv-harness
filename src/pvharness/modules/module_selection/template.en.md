# Introduction

The purpose of this report is to identify the combination of photovoltaic module and mounting configuration that maximizes the photovoltaic power installed on the area available to the project.

The available geometry determines the mounting configuration and the installable power. The choice of module is completed with the electrical and mechanical admissibility verification.

# Design data

## Geometry available for placement

| Parameter | Value |
|------------|---------|
| Available usable length | @@AVAILABLE_LENGTH@@ m |
| Available usable width | @@AVAILABLE_WIDTH@@ m |
| Type of placement | @@MOUNTING_TYPE@@ |
| Gap between modules | @@MODULE_GAP_MM@@ mm |
| Plane tilt (FV-MC-01) | @@TILT@@° |
| Maximum lateral overhang admitted per side | @@MAX_OVERHANG@@ m |
| Maximum number of transverse rows | @@MAX_ROWS@@ |
| Minimum clearance at each end | @@END_CLEARANCE_MIN@@ m |
| Maximum length of each rail segment | @@RAIL_SEGMENT_MAX@@ m |
| Gap at an expansion break | @@EXPANSION_GAP_MM@@ mm |
| Maintenance passages | @@WALKWAY_COUNT@@ of @@WALKWAY_WIDTH@@ m |
| Modules removed manually | @@MANUAL_REMOVED_MODULES@@ |

## Mounting configurations evaluated

| Configuration | Description |
|--------------|-------------|
| Portrait | Upright module: the longer side is transverse to the longitudinal axis of the structure. |
| Landscape | Module rotated 90° from Portrait, with the longer side parallel to the longitudinal axis of the structure. |

## Admissibility requirements

| Requirement | Condition |
| :--- | :--- |
| Commercial availability | Verifiable in @@MARKET@@ |
| IEC 61215 certification | Required |
| IEC 61730 certification | Required |
| Maximum system voltage | Compatible with @@SYSTEM_VOLTAGE@@ V DC |
| Official datasheet | Available |
| Dimensional information | Available |

A candidate is eligible when its commercial availability is verified, it has complete electrical data, it admits the required system voltage, it has at least one admissible geometric configuration and it records no non-compliance. Pending certifications and datasheets must be obtained before purchase.

## Candidate modules

| ID | Manufacturer | Model | Technology | Power [Wp] | Length [mm] | Width [mm] | Thickness [mm] | Weight [kg] | Efficiency [%] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|---------------:|
@@ROWS_CANDIDATES@@

# General calculation methodology

## Variables used

| Symbol | Description | Unit |
|----------|-------------|---------|
| $L_{disp}$ | Available length | m |
| $W_{disp}$ | Available width | m |
| $L_m$ | Module length | m |
| $W_m$ | Module width | m |
| $g$ | Gap between modules | m |
| $\beta$ | Tilt of the module plane | ° |
| $a_t$ | Transverse side of the module | m |
| $a_l$ | Longitudinal side of the module | m |
| $F$ | Number of transverse rows | - |
| $F_{max}$ | Maximum number of transverse rows | - |
| $v$ | Lateral overhang per side | m |
| $v_{max}$ | Maximum lateral overhang admitted per side | m |
| $N$ | Number of modules | - |
| $N_r$ | Modules removed manually | - |
| $L_{oc}$ | Length occupied by the row | m |
| $h_{min}$ | Minimum clearance at each end | m |
| $n_c$, $n_p$ | Expansion breaks and maintenance passages | - |
| $P_{STC}$ | Rated module power | Wp |
| $P_p$, $P_l$ | Installed power in Portrait and Landscape | kWp |
| $P_{max}$ | Maximum installable power | kWp |

# Calculation

## Transverse rows and lateral overhang

The transverse side $a_t$ is $L_m$ in Portrait and $W_m$ in Landscape; the longitudinal side $a_l$ is the other one. The number of rows admitted by the available width is determined with the horizontal projection of the transverse side, allowing the maximum lateral overhang adopted.

$$
F = \min \left( F_{max},\; \left\lfloor \frac{W_{disp} + 2\,v_{max} + g}{a_t \cos\beta + g} \right\rfloor \right)
$$

The resulting lateral overhang per side is:

$$
v = \max \left( 0,\; \frac{F\,a_t \cos\beta + (F-1)\,g - W_{disp}}{2} \right)
$$

When $F = 0$ the configuration is not admissible. For this project $F_{max} = @@MAX_ROWS@@$ and $v_{max} = @@MAX_OVERHANG@@$ m are adopted.

## Number of modules and installable power

The row is divided into rail segments separated by expansion breaks and maintenance passages. The length occupied by a row of $n$ modules is:

$$
L_{oc}(n) = n\,a_l + (n-1)\,g + n_c\,(g_c - g) + n_p\,(w_p - g)
$$

where $g_c$ is the gap at the break and $w_p$ the passage width. The modules per row are the largest $n$ that keeps the clearance at both ends, and the total number is:

$$
N = F \cdot \left( \max \{ n : L_{oc}(n) \le L_{disp} - 2\,h_{min} \} - N_r \right)
$$

The installed power is:

$$
P = \frac{N \cdot P_{STC}}{1000}
$$

## Optimum configuration

The optimum configuration of each module is the one that produces the highest installed power:

$$
P_{max} = \max \left( P_p,\; P_l \right)
$$

## Electrical verification

Maximum cell temperature:

$$ T_{c,max} = T_{amb,max} + \frac{NMOT - 20}{800} \cdot G $$

Open-circuit voltage at minimum temperature:

$$ V_{oc,cold} = V_{oc} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{min} - 25)\right] $$

Maximum power voltage at maximum cell temperature, using the $V_{oc}$ coefficient as an approximation:

$$ V_{mp,hot} = V_{mp} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{c,max} - 25)\right] $$

$T_{amb,max} = @@AMBIENT_MAX@@$ °C, $T_{min} = @@AMBIENT_MIN@@$ °C, $G = @@IRRADIANCE@@$ W/m² and a design current $I_{sc} \cdot @@CURRENT_FACTOR@@$ are adopted.

## Catalogue mechanical verification

The equivalent design load results from dividing the test load by @@SAFETY_FACTOR@@ (IEC 61215).

> **Warning:** the capacity of the module against the local wind suction is not verified in this report and could be insufficient. It will be verified in the wind report (FV-MC-04), whose result may force a change of module, of its fixing or of the tilt.

## Selection criterion

Among the eligible candidates the one with the highest maximum installable power is selected and, for equal power, the one with the lowest weight per module.

# Results

## Geometric evaluation

| ID | Power [Wp] | Portrait modules | Portrait power [kWp] | Landscape modules | Landscape power [kWp] |
|------|------:|------:|------:|------:|------:|
@@ROWS_INDIVIDUAL@@

| ID | Configuration | Rows | Projected width [m] | Overhang per side [m] | Occupied length [m] | Admissible |
|------|------|------:|------:|------:|------:|------|
@@ROWS_GEOMETRY@@

## Admissibility

| ID | Availability | IEC 61215 | IEC 61730 | Datasheet | Max. voltage [V] | Electrical data | Eligible |
|------|------|------|------|------|------:|------|------|
@@ROWS_ADMISSIBILITY@@

## Electrical verification of the candidates

| ID | Voc STC [V] | Vmp STC [V] | Isc [A] | Max. cell T [°C] | Voc at Tmin [V] | Vmp at max. cell T [V] | Design Isc [A] | Max. modules/string at @@SYSTEM_VOLTAGE@@ V | Max. modules/string at @@ALT_VOLTAGE@@ V |
|------|------:|------:|------:|------:|------:|------:|------:|------:|------:|
@@ROWS_ELECTRICAL@@

## Mechanical verification of the candidates

| ID | Weight [kg] | Weight per unit area [kPa] | Reported test load [Pa] |
|------|------:|------:|------|
@@ROWS_MECHANICAL@@

## Ranking of alternatives

| Ranking | ID | Optimum configuration | Number of modules | Maximum installable power [kWp] | Weight per module [kg] | Eligible |
|---------:|------|------|------:|------:|------:|------|
@@ROWS_RANKING@@

# Conclusions

## Justification of the selection

The adopted alternative has the highest installable photovoltaic power among the eligible candidates, @@SELECTED_KWP@@ kWp in @@SELECTED_CONFIGURATION@@ configuration.

Number of eligible alternatives that reach that same power: @@TIE_COUNT@@. Among them, the criterion of lowest weight per module selects @@SELECTED_ID@@ with @@SELECTED_WEIGHT@@ kg.

## Adopted parameters

The following values are the input data of the later reports.

| Parameter | Value |
|-----------|--------|
| ID | @@SELECTED_ID@@ |
| Manufacturer | @@SELECTED_BRAND@@ |
| Model | @@SELECTED_MODEL@@ |
| Cell technology | @@SELECTED_TECHNOLOGY@@ |
| Rated power [Wp] | @@SELECTED_POWER@@ |
| Length [mm] | @@SELECTED_LENGTH@@ |
| Width [mm] | @@SELECTED_WIDTH@@ |
| Thickness [mm] | @@SELECTED_THICKNESS@@ |
| Weight [kg] | @@SELECTED_WEIGHT@@ |
| Efficiency [%] | @@SELECTED_EFFICIENCY@@ |
| Adopted configuration | @@SELECTED_CONFIGURATION@@ |
| Maximum number of modules | @@SELECTED_COUNT@@ |
| Installed photovoltaic power [kWp] | @@SELECTED_KWP@@ |
| Use of the available length [%] | @@SELECTED_USE_PCT@@ |
| Lateral overhang per side [m] | @@SELECTED_OVERHANG@@ |
| Free length at each end [m] | @@SELECTED_END_CLEARANCE@@ |
| Modules removed for structure, expansion and access | @@REMOVED_MODULES@@ |
| Rail segments | @@SELECTED_SEGMENTS@@ |
| Expansion breaks | @@SELECTED_BREAKS@@ |
| Maintenance passages | @@SELECTED_WALKWAYS@@ |

The use is the ratio between the length occupied by the module row and the available length.

# References

- IEC 61215 - Terrestrial Photovoltaic (PV) Modules – Design Qualification and Type Approval.
- IEC 61730 - Photovoltaic (PV) Module Safety Qualification.
- Official datasheets of the manufacturers evaluated.
- Technical and commercial documentation used in the survey of alternatives.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Available usable length | @@AVAILABLE_LENGTH@@ m |
| Available usable width | @@AVAILABLE_WIDTH@@ m |
| Plane tilt | @@TILT@@° |
| System voltage | @@SYSTEM_VOLTAGE@@ V DC |
| Design ambient temperatures | @@AMBIENT_MIN@@ °C to @@AMBIENT_MAX@@ °C |
| Design irradiance | @@IRRADIANCE@@ W/m² |

## Annex B - Graphic evidence

![Mounting configurations](./assets/mounting_configurations.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Cross-section of the mounting configurations of the selected module on the available width.
:::

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $F$ | Number of transverse rows | - |
| $v$ | Lateral overhang per side | m |
| $L_{oc}$ | Length occupied by the row | m |
| $N$ | Number of modules | - |
| $P_{max}$ | Maximum installable power | kWp |

## Annex D - Sources of the evaluated modules

@@LIST_SOURCES@@

Before purchase, the official datasheet and the dimensional drawing issued by the manufacturer must be added for each alternative.
