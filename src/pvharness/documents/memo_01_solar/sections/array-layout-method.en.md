@@CLAUSE_METHOD_GOAL@@

## Purpose of the methodology

@@CLAUSE_METHOD_OBJECTIVE@@

## Sequence of the placement

The calculation sequence adopted is the following:

![Calculation sequence of the array placement](./assets/layout_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the array placement.
:::

Each stage uses the results of the previous one: the geometry of each arrangement determines the number of modules and, with it, the peak power.

## Variables of the placement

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
- inverter selection;
- the production estimate.

The shading calculation is developed in the horizon and shading chapter of this report, and the other analyses in specific complementary reports.
