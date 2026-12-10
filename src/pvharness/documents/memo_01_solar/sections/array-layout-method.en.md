@@CLAUSE_METHOD_GOAL@@

### Purpose of the methodology

@@CLAUSE_METHOD_OBJECTIVE@@

### General sequence

The calculation sequence adopted is the following:

![Calculation sequence of the array placement](./assets/layout_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Calculation sequence of the array placement.
:::

Each stage uses the results of the previous one: the geometry of each arrangement determines the number of modules and, with it, the peak power.

### Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
@@CLAUSE_VARIABLE_SIZES@@
| $g$ | Gap between modules | m |
| $\beta$ | Array tilt | ° |
| $N$ | Number of modules | - |
| $P_{pico}$ | Array peak power | kWp |

### Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
@@CLAUSE_MODEL_ROW@@
| Horizontal projection | Transverse width occupied and overhang |

The gap between modules and the tilt are project data@@CLAUSE_WIND_TILT_CHECK@@

### Formulation

#### Module arrangement

@@CLAUSE_ARRANGEMENT@@

$$ N = \left\lfloor \frac{L + g}{a + g} \right\rfloor $$

@@CLAUSE_ARRANGEMENT_LIMIT@@

@@CLAUSE_TRANSVERSE@@

$$ b_{proy} = b \cdot \cos\beta $$

@@CLAUSE_OVERHANG@@

$$ v = \max\left(0, \frac{b_{proy} - W}{2}\right) $$

### Scope of the methodology

This report defines the placement and peak power of the array. It does not include:

- the wind and tilt verification;
- the shading calculation;
- inverter selection;
- the production estimate.

These analyses are developed in specific complementary reports.
