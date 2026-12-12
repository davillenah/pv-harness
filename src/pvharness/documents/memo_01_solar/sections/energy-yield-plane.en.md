## Incidence angle model

The ASHRAE model (Souka and Safwat, 1966) is applied to the direct radiation of each hour of the mean day of each month, and the loss is referred to the total irradiation on the plane:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

Where:

- $IAM$: incidence angle modifier, dimensionless (1 at normal incidence).
- $\theta$: angle of incidence of the direct radiation on the array plane, in degrees.
- $b_0$: coefficient of the ASHRAE model, declared for the adopted module.

## Model of the shade between rows

Long parallel rows on a horizontal surface are considered, with one module in depth. For the mean day of each month the inclined part of a row shaded by the previous one is calculated hour by hour from the sun profile angle, and the direct radiation of that part is deducted. The first row receives no shade, so the loss of the field is that of a shaded row weighted by $(F-1)/F$.

The shaded fraction $f_s$ of the inclined length of a row is:

$$ f_s = 1 - \frac{\tan\varepsilon_p \cdot p}{l\,(\sin\beta + \tan\varepsilon_p \cos\beta)} \qquad \varepsilon_p = \arctan\frac{\sin\alpha_s}{\cos\alpha_s\,\cos(\gamma_s - \gamma)} $$

Where:

- $f_s$: share of the inclined length of the rear row in shade, between 0 and 1.
- $\varepsilon_p$: sun profile angle, the one its projection on the plane perpendicular to the rows makes with the horizontal, in degrees.
- $p$: pitch between the leading edges of consecutive rows, in m.
- $l$: inclined length of a row, in m.
- $\beta$: tilt of the plane, in degrees.
- $\alpha_s$, $\gamma_s$: sun altitude and azimuth, and $\gamma$ the plane azimuth, in degrees.
- $F$: number of rows of the field.

## Incidence angle and obstacle loss

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@INC_TILT@@° / @@INC_AZIMUTH@@° (North towards East) |
| Coefficient $b_0$ | @@INC_B0@@ |
| Incidence angle loss | @@INC_INCIDENCE_LOSS@@ % |

@@INC_OBSTACLES@@

## Loss by shade between rows

| **Parameter** | **Value** |
|---|---|
| Tilt / azimuth | @@ROW_TILT@@° / @@ROW_AZIMUTH@@° (North towards East) |
| Rows | @@ROW_ROWS@@ |
| Row pitch | @@ROW_PITCH@@ m |
| Projected depth of a row | @@ROW_DEPTH@@ m |
| Inclined length of a row | @@ROW_SLOPE@@ m |

The monthly losses are those of the whole field: the first row receives no shade and the others do.

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Monthly loss by shade between rows](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figure 3. Monthly loss by shade between rows.
:::

The calculation is geometric. It does not include the electrical effect of partial shade, the diffuse radiation hidden by the rows, sloping ground or obstacles of the surroundings.
