# Introduction

The purpose of this study is to define the placement of the photovoltaic array: the number of modules that fit, the resulting peak power and the plan geometry of the array.

@@CLAUSE_SIZING_BASIS@@

The module arrangement depends on the tilt and azimuth defined in report PV-CR-01 and on the dimensions of the module adopted in report PV-CR-02. @@CLAUSE_WIND_TILT_INPUT@@

@@CLAUSE_RESULT_INTRO@@ @@CLAUSE_RESULT_CONSUMERS@@

# Design data

@@CLAUSE_DATA_INTRO@@

@@CLAUSE_AVAILABLE_HEADING@@

| **Parameter** | **Value** | **Source** |
|---|---|---|
@@CLAUSE_AVAILABLE_ROWS@@
| Array azimuth | @@AZIMUTH@@° (N→E) | PV-CR-01 |
| Initial tilt | @@TILT@@° | PV-CR-01 |
| Gap between modules | @@MODULE_GAP_MM@@ mm | Project criterion |

## Adopted module

The module is the one adopted in PV-CR-02: @@MODULE_MODEL@@, @@MODULE_POWER@@ Wp and @@MODULE_LENGTH_MM@@ × @@MODULE_WIDTH_MM@@ mm.

# General calculation methodology

@@CLAUSE_METHOD_GOAL@@

## Purpose of the methodology

@@CLAUSE_METHOD_OBJECTIVE@@

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the array placement](./assets/layout_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the array placement.
:::

Each stage uses the results of the previous one: the geometry of each arrangement determines the number of modules and, with it, the peak power.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
@@CLAUSE_VARIABLE_SIZES@@
| $g$ | Gap between modules | m |
| $\beta$ | Array tilt | ° |
| $N_{m}$ | Number of modules | - |
| $P_{pico}$ | Array peak power | kWp |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
@@CLAUSE_MODEL_ROW@@
| Horizontal projection | Transverse width occupied and overhang |

The gap between modules and the tilt are project data@@CLAUSE_WIND_TILT_CHECK@@

## Formulation

### Module arrangement

@@CLAUSE_ARRANGEMENT@@

$$ N_{m} = \left\lfloor \frac{L + g}{l_{\parallel} + g} \right\rfloor $$

@@CLAUSE_ARRANGEMENT_LIMIT@@

@@CLAUSE_TRANSVERSE@@

@@CLAUSE_DEPTH_FORMULA@@

@@CLAUSE_OVERHANG@@

$$ v = \max\left(0, \frac{B_{proj} - W}{2}\right) $$

## Scope of the methodology

This report defines the placement and peak power of the array. It does not include:

- the wind and tilt verification;
- the shading calculation;
- inverter selection;
- the production estimate.

These analyses are developed in specific complementary reports.

# Calculation

## Comparison of arrangements

Three arrangements are compared, with tilt $\beta = @@TILT@@^\circ$ towards an azimuth of @@AZIMUTH@@°. Options A and B use the module adopted in PV-CR-02; option C is included as a reference with a smaller module.

| **Op.** | **Module** | **Arrangement** | **No.** | **kWp** | **Projected width [m]** | **Overhang per side [m]** | **Module area [m²]** | **Eff. [%]** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_OPTIONS@@

- **Option A (landscape):** has an overhang of @@LANDSCAPE_OVERHANG@@ m per side over the @@AVAILABLE_WIDTH@@ m width, with the smallest surface exposed to wind, and reaches @@LANDSCAPE_SHARE_PCT@@ % of the power of option B.
- **Option B (portrait):** has an overhang of @@PORTRAIT_OVERHANG@@ m per side.
- **Option C (portrait, smaller module):** overhang of @@REFERENCE_OVERHANG@@ m per side and @@REFERENCE_KWP@@ kWp.

![@@CLAUSE_PLAN_CAPTION@@](./assets/pv_field_plan.png){ width=90% }

::: {custom-style="Anexo"}
Figure 2. @@CLAUSE_PLAN_CAPTION@@.
:::

> **Note.** The side overhang corresponds to the module in @@ADOPTED_ORIENTATION@@ position on @@CLAUSE_WIDTH_BASIS@@. @@CLAUSE_WIND_EDGES@@

## Adopted arrangement

**Option @@ADOPTED_OPTION@@** is adopted, corresponding to the arrangement that installs more power with the module adopted in PV-CR-02: @@ADOPTED_COUNT@@ modules of @@MODULE_POWER@@ Wp in @@ADOPTED_ORIENTATION@@ arrangement, **@@ADOPTED_KWP@@ kWp**@@CLAUSE_ADOPTED_SCOPE@@.

| **Parameter** | **Value** |
|---|---|
| Number of modules | @@ADOPTED_COUNT@@ |
| Peak power | @@ADOPTED_KWP@@ kWp |
| Module pitch | @@ADOPTED_PITCH_MM@@ mm |
| Occupied length | @@ADOPTED_OCCUPIED@@ m of @@AVAILABLE_LENGTH@@ m |
| Rail segments | @@ADOPTED_SEGMENTS@@ |
| Expansion breaks | @@ADOPTED_BREAKS@@ |
| Maintenance passages | @@ADOPTED_WALKWAYS@@ |
| Free length at each end | @@ADOPTED_END_CLEARANCE@@ m |
| Projected width | @@ADOPTED_PROJECTED_WIDTH@@ m |
| Overhang per side | @@ADOPTED_OVERHANG@@ m |
| Rise of the high edge over the low edge | @@ADOPTED_RISE@@ m |
| Module area | @@ADOPTED_AREA@@ m² |

@@CLAUSE_WIND_OVERHANG@@

## Implantation areas

@@TABLE_AREAS@@

# Results

## Summary

| **Result** | **Value** |
|---|---|
| Number of modules | @@TOTAL_COUNT@@ |
| Peak power | @@TOTAL_KWP@@ kWp |
| Azimuth / initial tilt | @@AZIMUTH@@° / @@TILT@@° |

# Conclusions

The adopted implantation holds @@TOTAL_COUNT@@ modules of @@MODULE_POWER@@ Wp, with a peak power of **@@TOTAL_KWP@@ kWp**, distributed as shown in the table of areas. This power is the input of the following reports.

@@CLAUSE_WIND_PENDING@@

# References

- PV-CR-01 Solar Resource Study.
- PV-CR-01 Design Basis.
- PV-CR-02 Photovoltaic Module Selection.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Latitude / longitude | @@LATITUDE@@° / @@LONGITUDE@@° |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° from North towards East |
@@CLAUSE_ANNEX_AREA@@
| Module | @@MODULE_POWER@@ Wp, @@MODULE_SIZE_MM@@ mm |
| Adopted arrangement | @@ADOPTED_OPTION@@: @@ADOPTED_COUNT@@ modules in @@ADOPTED_ORIENTATION@@ arrangement, @@ADOPTED_KWP@@ kWp |

## Annex B - Graphical evidence

### Array layout

![@@CLAUSE_PLAN_CAPTION@@](./assets/pv_field_plan.png)

### Calculation diagrams

![Calculation sequence of the array placement](./assets/layout_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
@@CLAUSE_ANNEX_VARIABLES@@
| $N_{m}$ | Number of modules | - |
| $P_{pico}$ | Peak power | kWp |
| $\beta$ | Tilt | ° |
