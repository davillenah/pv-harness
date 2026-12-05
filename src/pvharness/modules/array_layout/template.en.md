# Introduction

The purpose of this study is to define the placement of the photovoltaic array on the existing structure: the number of modules that fit, the resulting peak power and the plan geometry of the array.

The array power is not determined from a demand: the array is installed on an existing steel structure @@AVAILABLE_LENGTH@@ m long and @@AVAILABLE_WIDTH@@ m wide, so the available area, not consumption, is what limits the power. For this reason the sizing is solved by available area.

The module arrangement depends on the tilt and azimuth defined in report FV-MC-01 and on the dimensions of the module adopted in report FV-MC-02. The tilt is taken as input and validated in report FV-MC-04.

The final result of the report is the number of modules, the peak power of the array and its distribution on the structure, which are input data for the wind and shading calculations, inverter selection and electrical design.

# Design data

The input data are the dimensions of the existing structure reported by the client, the orientation of the array and the dimensions of the adopted module.

## Available structure

| **Parameter** | **Value** | **Source** |
|---|---|---|
| Structure length | @@AVAILABLE_LENGTH@@ m | Client |
| Structure width | @@AVAILABLE_WIDTH@@ m | Client |
| Strip area | @@STRIP_AREA@@ m² | Calculation |
| Array azimuth | @@AZIMUTH@@° (N→E) | FV-MC-01 |
| Initial tilt | @@TILT@@° | FV-MC-01 |
| Gap between modules | @@MODULE_GAP_MM@@ mm | Project criterion |

## Adopted module

The module is the one defined in FV-MC-02: @@MODULE_MODEL@@, @@MODULE_POWER@@ Wp and @@MODULE_LENGTH_MM@@ × @@MODULE_WIDTH_MM@@ mm.

# General calculation methodology

The placement determines how many modules fit along the structure and how far they overhang its width, according to the chosen arrangement.

## Purpose of the methodology

The methodology compares module arrangements, landscape and portrait, and adopts the one that makes the best use of the available structure.

## General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the array placement](./assets/secuencia_implantacion.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the array placement.
:::

Each stage uses the results of the previous one: the geometry of each arrangement determines the number of modules and, with it, the peak power.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $L$ | Structure length | m |
| $W$ | Structure width | m |
| $a$, $b$ | Module sides parallel and transverse to the structure | m |
| $g$ | Gap between modules | m |
| $\beta$ | Array tilt | ° |
| $N$ | Number of modules | - |
| $P_{pico}$ | Array peak power | kWp |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Single-row arrangement | Number of modules along the structure |
| Horizontal projection | Transverse width occupied and overhang |

The gap between modules and the tilt are project data; the tilt is validated against wind in report FV-MC-04.

## Formulation

### Module arrangement

The modules are arranged in a single row along the structure. If the module side parallel to the structure is $a$ (in m) and the gap between modules is $g$, the number that fits in the length $L$ is:

$$ N = \left\lfloor \frac{L + g}{a + g} \right\rfloor $$

This is the geometric maximum. The positions needed for end clearance, expansion breaks and maintenance passages defined in report FV-MC-02 are deducted from it.

The width each module occupies transverse to the structure, projected on the horizontal plane, is:

$$ b_{proy} = b \cdot \cos\beta $$

where $b$ is the module side transverse to the structure and $\beta$ the tilt. The overhang per side, relative to the structure width $W$, is:

$$ v = \max\left(0, \frac{b_{proy} - W}{2}\right) $$

## Scope of the methodology

This report defines the placement and peak power of the array. It does not include:

- the wind and tilt verification;
- the shading calculation;
- inverter selection;
- the production estimate.

These analyses are developed in specific complementary reports.

# Calculation

## Comparison of arrangements

Three arrangements are compared, with tilt $\beta = @@TILT@@^\circ$ towards an azimuth of @@AZIMUTH@@°. Options A and B use the module adopted in FV-MC-02; option C is included as a reference with a smaller module.

| **Op.** | **Module** | **Arrangement** | **No.** | **kWp** | **Projected width [m]** | **Overhang per side [m]** | **Module area [m²]** | **Eff. [%]** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_OPTIONS@@

- **Option A (landscape):** has an overhang of @@LANDSCAPE_OVERHANG@@ m per side over the @@AVAILABLE_WIDTH@@ m width, with the smallest surface exposed to wind, and reaches @@LANDSCAPE_SHARE_PCT@@ % of the power of option B.
- **Option B (portrait):** has an overhang of @@PORTRAIT_OVERHANG@@ m per side.
- **Option C (portrait, smaller module):** overhang of @@REFERENCE_OVERHANG@@ m per side and @@REFERENCE_KWP@@ kWp.

![Plan of the photovoltaic array and detail of the module overhang relative to the existing structure](./assets/planta_campo_fv.png){ width=90% }

::: {custom-style="Anexo"}
Figure 2. Plan of the photovoltaic array and detail of the module overhang relative to the existing structure.
:::

> **Note.** The side overhang corresponds to the module in @@ADOPTED_ORIENTATION@@ position on a structure @@AVAILABLE_WIDTH@@ m wide. Its fixing and the effect of wind on the edges are analysed in report FV-MC-04.

## Adopted arrangement

**Option @@ADOPTED_OPTION@@** is adopted, corresponding to the configuration selected in report FV-MC-02: @@ADOPTED_COUNT@@ modules of @@MODULE_POWER@@ Wp in @@ADOPTED_ORIENTATION@@ arrangement, **@@ADOPTED_KWP@@ kWp**.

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

The overhang of @@ADOPTED_OVERHANG@@ m per side of the adopted arrangement conditions the wind action on the array, which is verified in FV-MC-04 together with the tilt.

# Results

## Summary

| **Result** | **Value** |
|---|---|
| Number of modules | @@ADOPTED_COUNT@@ |
| Peak power | @@ADOPTED_KWP@@ kWp |
| Distribution | One row of @@ADOPTED_COUNT@@ modules in @@ADOPTED_ORIENTATION@@ arrangement over @@ADOPTED_OCCUPIED@@ m |
| Azimuth / initial tilt | @@AZIMUTH@@° / @@TILT@@° |

# Conclusions

The existing @@AVAILABLE_LENGTH@@ m × @@AVAILABLE_WIDTH@@ m structure holds @@ADOPTED_COUNT@@ modules of @@MODULE_POWER@@ Wp in @@ADOPTED_ORIENTATION@@ arrangement, with a peak power of **@@ADOPTED_KWP@@ kWp**. This power, limited by the available area, is the input of the following reports.

The verification of the tilt and of the wind resistance is pending (FV-MC-04); if it is not met, the placement must be reviewed starting from this report.

# References

- FV-MC-01 Solar Resource Study.
- FV-MC-02 Photovoltaic Module Selection.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Latitude / longitude | @@LATITUDE@@° / @@LONGITUDE@@° |
| Tilt / azimuth | @@TILT@@° / @@AZIMUTH@@° from North towards East |
| Structure area | @@AVAILABLE_LENGTH@@ m × @@AVAILABLE_WIDTH@@ m (@@STRIP_AREA@@ m²) |
| Module | @@MODULE_POWER@@ Wp, @@MODULE_SIZE_MM@@ mm |
| Adopted arrangement | @@ADOPTED_OPTION@@: @@ADOPTED_COUNT@@ modules in @@ADOPTED_ORIENTATION@@ arrangement, @@ADOPTED_KWP@@ kWp |

## Annex B - Graphical evidence

### Array layout

![PV array plan](./assets/planta_campo_fv.png)

### Calculation diagrams

![Placement sequence](./assets/secuencia_implantacion.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $L$ | Structure length | m |
| $W$ | Structure width | m |
| $N$ | Number of modules | - |
| $P_{pico}$ | Peak power | kWp |
| $\beta$ | Tilt | ° |
