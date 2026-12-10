## Modelo del ángulo de incidencia

Se aplica el modelo ASHRAE a la radiación directa de cada hora del día medio de cada mes, y la pérdida se refiere a la irradiación total sobre el plano:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

## Modelo de la sombra entre filas

Se consideran filas largas y paralelas sobre una superficie horizontal, con un módulo en profundidad. Para el día medio de cada mes se calcula, hora por hora, la parte inclinada de una fila que queda a la sombra de la anterior según el ángulo de perfil del Sol, y se descuenta la radiación directa de esa parte. La primera fila no recibe sombra.


## Transposición al plano del generador

La irradiación anual sobre el plano del generador difiere de la horizontal en **@@MEMO_TRANSPOSITION_GAIN@@ %**, según la inclinación y el acimut adoptados y el modelo de transposición de la memoria de recurso solar.

## Pérdida por ángulo de incidencia y obstáculos

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@INC_TILT@@° / @@INC_AZIMUTH@@° (Norte hacia el Este) |
| Coeficiente $b_0$ | @@INC_B0@@ |
| Pérdida por ángulo de incidencia | @@INC_INCIDENCE_LOSS@@ % |

@@INC_OBSTACLES@@

## Pérdida por sombra entre filas

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@ROW_TILT@@° / @@ROW_AZIMUTH@@° (Norte hacia el Este) |
| Filas | @@ROW_ROWS@@ |
| Paso entre filas | @@ROW_PITCH@@ m |
| Fondo proyectado de una fila | @@ROW_DEPTH@@ m |
| Longitud inclinada de una fila | @@ROW_SLOPE@@ m |

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Pérdida mensual por sombra entre filas](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figura 3. Pérdida mensual por sombra entre filas.
:::

El cálculo es geométrico. No incluye el efecto eléctrico de la sombra parcial, la radiación difusa que ocultan las filas, el terreno en pendiente ni obstáculos del entorno.
