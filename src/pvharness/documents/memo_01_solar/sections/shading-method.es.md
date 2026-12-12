Las pérdidas por sombras y por razones geométricas dependen de la posición del Sol en cada instante y de la ubicación de los obstáculos respecto de los módulos, por lo que no pueden estimarse con un factor único.

## Objetivo de la metodología

La metodología calcula, hora por hora y módulo por módulo, si el Sol es visible desde el generador, y determina la energía de la componente directa que se pierde por sombra y por ángulo de incidencia.

## Secuencia del sombreado

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de sombras y pérdidas geométricas](./assets/shading_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia de cálculo de sombras y pérdidas geométricas.
:::

La posición del Sol se obtiene con el modelo de geometría solar de esta memoria, y la sombra de cada obstáculo se verifica trazando el rayo desde el módulo hacia el Sol.

## Variables del sombreado

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $\alpha_s$ | Elevación solar | ° |
| $A_s$ | Acimut solar | ° |
| $\theta$ | Ángulo de incidencia sobre el módulo | ° |
| $b_0$ | Coeficiente del modelo ASHRAE | - |
| IAM | Modificador del ángulo de incidencia | - |
| $h$ | Altura del obstáculo sobre los módulos | m |
| $d$ | Distancia mínima libre de sombra | m |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Geometría solar (Cooper, Klein) | Posición horaria del Sol |
| Trazado de rayos hacia el Sol | Sombra de obstáculos cilíndricos |
| ASHRAE | Pérdida por ángulo de incidencia |
| Transposición de Liu y Jordan | Componentes directa y difusa sobre el plano |

Se descuenta únicamente la componente directa en los módulos sombreados, ya que la componente difusa se mantiene.

## Formulación del sombreado

### Sombreado entre filas

Al instalarse los módulos en un único plano, sin otras filas delante, no hay sombra entre filas. El plano tiene un desnivel de @@EDGE_RISE@@ m entre sus bordes (@@CHORD@@ m · sen @@TILT@@°), sin objetos por delante.

### Sombras de obstáculos

@@OBSTACLES_IDENTIFIED@@, a @@OBSTACLE_DISTANCES@@ m del inicio de la estructura aproximadamente. Sus posiciones y diámetros se midieron sobre la imagen (escala tomada del largo de @@STRUCTURE_LENGTH@@ m de la estructura, con el norte hacia arriba), y su altura es desconocida. Para cada hora del día medio de cada mes se determina la posición del sol y se verifica, módulo por módulo, si el rayo hacia el sol atraviesa el cilindro vertical que representa a cada @@OBSTACLE@@. Si el módulo está sombreado, se descuenta su componente directa; la componente difusa se mantiene. El cálculo se repite para distintas alturas del tope del @@OBSTACLE@@ sobre el plano de los módulos.

### Pérdida por ángulo de incidencia

Se aplica el modelo ASHRAE sobre la componente directa:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) \qquad b_0 = @@B0@@ $$

### Distancia mínima a obstáculos

Un obstáculo de altura $h$ sobre el plano de los módulos no proyecta sombra si está a una distancia

$$ d \geq \frac{h}{\tan \alpha_s} $$

siendo $\alpha_s$ la elevación solar. En el solsticio de invierno, al mediodía, es de @@WINTER_ELEVATION@@°.

## Alcance de la metodología

La presente memoria cuantifica las pérdidas por sombras y por ángulo de incidencia del generador. No comprende:

- la sombra proyectada sobre el suelo;
- las pérdidas por desajuste eléctrico en sombreado parcial;
- la verificación estructural;
- la evaluación económica.

Los análisis anteriores se desarrollan en memorias complementarias específicas.
