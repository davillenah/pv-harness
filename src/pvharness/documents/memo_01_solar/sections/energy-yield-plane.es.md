## Modelo del ángulo de incidencia

Se aplica el modelo ASHRAE (Souka y Safwat, 1966) a la radiación directa de cada hora del día medio de cada mes, y la pérdida se refiere a la irradiación total sobre el plano:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

Donde:

- $IAM$: factor de ángulo de incidencia, adimensional (1 con incidencia normal).
- $\theta$: ángulo de incidencia de la radiación directa sobre el plano del generador, en grados.
- $b_0$: coeficiente del modelo ASHRAE, declarado para el módulo adoptado.

## Modelo de la sombra entre filas

Se consideran filas largas y paralelas sobre una superficie horizontal, con un módulo en profundidad. Para el día medio de cada mes se calcula, hora por hora, la parte inclinada de una fila que queda a la sombra de la anterior según el ángulo de perfil del Sol, y se descuenta la radiación directa de esa parte. La primera fila no recibe sombra, de modo que la pérdida del campo es la de una fila sombreada ponderada por $(F-1)/F$.

La fracción sombreada $f_s$ de la longitud inclinada de una fila es:

$$ f_s = 1 - \frac{\tan\varepsilon_p \cdot p}{l\,(\sin\beta + \tan\varepsilon_p \cos\beta)} \qquad \varepsilon_p = \arctan\frac{\sin\alpha_s}{\cos\alpha_s\,\cos(\gamma_s - \gamma)} $$

Donde:

- $f_s$: fracción de la inclinada de la fila posterior en sombra, entre 0 y 1.
- $\varepsilon_p$: ángulo de perfil del Sol, el que forma con la horizontal su proyección en el plano perpendicular a las filas, en grados.
- $p$: paso entre los bordes delanteros de filas consecutivas, en m.
- $l$: longitud inclinada de una fila, en m.
- $\beta$: inclinación del plano, en grados.
- $\alpha_s$, $\gamma_s$: altura y acimut del Sol, y $\gamma$ el acimut del plano, en grados.
- $F$: cantidad de filas del campo.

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

Las pérdidas mensuales son las del campo completo: la primera fila no recibe sombra y las demás sí.

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Pérdida mensual por sombra entre filas](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figura 3. Pérdida mensual por sombra entre filas.
:::

El cálculo es geométrico. No incluye el efecto eléctrico de la sombra parcial, la radiación difusa que ocultan las filas, el terreno en pendiente ni obstáculos del entorno.
