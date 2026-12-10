## Incidence angle model

The ASHRAE model is applied to the direct radiation of each hour of the mean day of each month, and the loss is referred to the total irradiation on the plane:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

## Model of the shade between rows

Long parallel rows on a horizontal surface are considered, with one module in depth. For the mean day of each month the inclined part of a row shaded by the previous one is calculated hour by hour from the sun profile angle, and the direct radiation of that part is deducted. The first row receives no shade.


## Transposition to the array plane

The annual irradiation on the array plane differs from the horizontal one by **@@MEMO_TRANSPOSITION_GAIN@@ %**, according to the adopted tilt and azimuth and the transposition model of the solar resource report.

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

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Monthly loss by shade between rows](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figure 3. Monthly loss by shade between rows.
:::

The calculation is geometric. It does not include the electrical effect of partial shade, the diffuse radiation hidden by the rows, sloping ground or obstacles of the surroundings.
