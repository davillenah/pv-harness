# Introduction

This report models the physical fit of each candidate photovoltaic module on @@CLAUSE_AVAILABLE_PLACE@@: for each candidate and each mounting configuration it determines how many rows and how many modules per row fit, the space they occupy and whether the configuration is admissible.

The report selects no module. Its measures are the input of the module selection (FV-MC-03), which combines them with the electrical and mechanical verification and with the eligibility rules.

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

@@ROWS_ORIENTATIONS@@

## Candidate modules

| ID | Manufacturer | Model | Technology | Power [Wp] | Length [mm] | Width [mm] | Thickness [mm] | Weight [kg] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|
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

# Calculation

## Transverse rows and lateral overhang

The transverse side $a_t$ is $L_m$ in Portrait and $W_m$ in Landscape; the longitudinal side $a_l$ is the other one. The number of rows admitted by the available width is determined with the horizontal projection of the transverse side, allowing the maximum lateral overhang adopted.

@@CLAUSE_ROW_METHOD@@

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

The power of each combination is $P = N \cdot P_{STC} / 1000$ in kWp.

# Results

## Fit of each candidate

@@CANDIDATE_COUNT@@ candidates were modelled in @@ORIENTATION_COUNT@@ configurations, that is @@COMBINATION_COUNT@@ combinations, of which @@ADMISSIBLE_COUNT@@ are admissible.

@@LIST_FIT@@

| ID | Configuration | Rows | Modules per row | Modules | Power [kWp] | Admissible |
|------|------|------:|------:|------:|------:|------|
@@ROWS_FIT@@

## Measures of each combination

| ID | Configuration | Row step [m] | Projected width [m] | Overhang per side [m] | Occupied length [m] | Use [%] | Clearance at each end [m] | Modules removed |
|------|------|------:|------:|------:|------:|------:|------:|------:|
@@ROWS_MEASURES@@

The use is the ratio between the length occupied by the module row and the available length.

# Conclusions

## Scope of the fit

The report delivers the fit measures of every candidate and selects none: the choice of the module belongs to report FV-MC-03, which starts from these measures.

# References

- Catalogue of candidate modules of the project.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Available usable length | @@AVAILABLE_LENGTH@@ m |
| Available usable width | @@AVAILABLE_WIDTH@@ m |
| Plane tilt | @@TILT@@° |

## Annex B - Graphic evidence

![Modules that fit by candidate and configuration](./assets/modules_fitted.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Number of modules that fit on @@CLAUSE_AVAILABLE_PLACE@@, by candidate and mounting configuration.
:::

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $F$ | Number of transverse rows | - |
| $v$ | Lateral overhang per side | m |
| $L_{oc}$ | Length occupied by the row | m |
| $N$ | Number of modules | - |
