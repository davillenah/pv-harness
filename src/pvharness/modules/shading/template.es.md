<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto cuantificar las pérdidas de energía que se producen por sombras sobre el generador y por razones geométricas, es decir, aquellas que dependen de la posición del Sol respecto del plano de los módulos y de los obstáculos del entorno.

Un módulo fotovoltaico produce energía proporcional a la radiación que recibe. Cuando un objeto proyecta su sombra sobre una parte del campo, esa parte deja de recibir la componente directa de la radiación, y la pérdida de potencia puede ser mayor que la superficie sombreada debido a la conexión en serie de las celdas. Por otra parte, cuando los rayos solares inciden con ángulos oblicuos sobre el vidrio, una fracción mayor se refleja, lo que constituye la pérdida por ángulo de incidencia.

En este proyecto los módulos se instalan en un único plano, a @@STRUCTURE_HEIGHT@@ m de altura, por lo que no existe sombreado mutuo entre filas ni obstáculos habituales a nivel de suelo. @@SITE_OBSERVATION@@

El resultado final del estudio es la pérdida anual de energía por sombras y por ángulo de incidencia, y la distancia mínima a la que deben ubicarse futuros obstáculos.

# Datos de diseño

La geometría del generador y las características del entorno inmediato se resumen a continuación. @@IMAGE_CONTENT@@

| **Parámetro** | **Valor** |
|---|---|
| Disposición | @@MODULE_COUNT@@ módulos a lo largo de @@STRUCTURE_LENGTH@@ m, sobre la estructura existente a @@STRUCTURE_HEIGHT@@ m |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Eje de la fila | Rumbo @@ROW_BEARING@@° (perpendicular al acimut del generador) |
| Módulo | @@MODULE_SIZE_MM@@ mm, @@ORIENTATION_DETAIL@@ |
| Entorno | Terreno llano; a @@STRUCTURE_HEIGHT@@ m de altura no hay arbolado que proyecte sombra sobre el campo |

![Imagen aérea de la zona de implantación, con la estructura existente y @@OBSTACLES_LOCATED@@](./assets/zona_de_implantacion.png){ width=80% }

::: {custom-style="Anexo"}
Figura 1. Imagen aérea de la zona de implantación, con la estructura existente y @@OBSTACLES_LOCATED@@.
:::

# Metodología general de cálculo

Las pérdidas por sombras y por razones geométricas dependen de la posición del Sol en cada instante y de la ubicación de los obstáculos respecto de los módulos, por lo que no pueden estimarse con un factor único.

## Objetivo de la metodología

La metodología calcula, hora por hora y módulo por módulo, si el Sol es visible desde el generador, y determina la energía de la componente directa que se pierde por sombra y por ángulo de incidencia.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de sombras y pérdidas geométricas](./assets/shading_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia de cálculo de sombras y pérdidas geométricas.
:::

La posición del Sol se obtiene con el modelo de geometría solar de la memoria FV-MC-01, y la sombra de cada obstáculo se verifica trazando el rayo desde el módulo hacia el Sol.

## Variables empleadas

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

## Formulación de los cálculos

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

La presente memoria cuantifica las pérdidas por sombras y por ángulo de incidencia del generador.

- la sombra proyectada sobre el suelo;
- las pérdidas por desajuste eléctrico en sombreado parcial;
- la verificación estructural;
- la evaluación económica.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Sombras de @@OBSTACLES_LOCATED@@

| **Altura del tope del @@OBSTACLE@@ sobre los módulos** | **Pérdida anual de energía** | **Módulos afectados** |
|:---:|:---:|:---:|
@@ROWS_HEIGHTS@@

Los módulos más afectados son los primeros del @@SECTOR@@; la sombra se produce con el sol bajo en el norte durante el invierno y al amanecer o atardecer.

![Trayectoria solar en los solsticios y en el equinoccio, y sectores de acimut ocupados por @@OBSTACLES@@](./assets/sun_path.png){ width=60% }

::: {custom-style="Anexo"}
Figura 3. Trayectoria solar en los solsticios y en el equinoccio, y sectores de acimut ocupados por @@OBSTACLES@@.
:::

![Pérdida anual de energía según la altura del tope de @@OBSTACLES@@ sobre los módulos](./assets/loss_vs_height.png){ width=70% }

::: {custom-style="Anexo"}
Figura 4. Pérdida anual de energía según la altura del tope de @@OBSTACLES@@ sobre los módulos.
:::

> **Nota.** Las posiciones de @@OBSTACLES@@ se midieron sobre la imagen aérea, con escala tomada de la longitud de la estructura, y su altura es desconocida. Los resultados se presentan para distintas alturas hipotéticas hasta que se releve la altura real.

## Pérdida por ángulo de incidencia

La pérdida anual es de @@INCIDENCE_PCT@@ % de la energía incidente.

## Distancia mínima libre de sombra

| **Altura del obstáculo sobre los módulos** | **Distancia mínima (sol a @@SUN_HIGH@@°)** | **Distancia mínima (sol a @@SUN_LOW@@°)** |
|:---:|:---:|:---:|
@@ROWS_DISTANCES@@

Todo equipo o estructura a instalar en el futuro (mástiles, luminarias, antenas) debe ubicarse al norte de los módulos fuera de esas distancias, o por debajo de su plano.

# Resultados

| **Pérdida** | **Valor** |
|---|---|
| Sombreado entre filas | 0 % (plano único) |
| Sombra de @@OBSTACLE_PLURAL@@ (altura estimada entre @@HEIGHT_LOW@@ y @@HEIGHT_HIGH@@ m sobre los módulos) | @@LOSS_LOW@@ % a @@LOSS_HIGH@@ % |
| Pérdida por ángulo de incidencia | @@INCIDENCE_PCT@@ % |
| Horizonte | Sin obstrucciones relevantes, salvo @@OBSTACLES@@ |

![Resumen de las pérdidas geométricas y por sombras](./assets/loss_summary.png){ width=65% }

::: {custom-style="Anexo"}
Figura 5. Resumen de las pérdidas geométricas y por sombras.
:::

# Conclusiones

El campo no tiene sombra entre módulos. Las únicas obstrucciones identificadas son @@OBSTACLES_COUNTED@@, cuya altura se desconoce: según ella la pérdida anual de energía varía entre @@LOSS_LOW@@ % y @@LOSS_HIGH@@ % (hasta @@LOSS_WORST@@ % si el tope estuviera @@HEIGHT_WORST@@ m sobre los módulos). La pérdida por ángulo de incidencia es de @@INCIDENCE_PCT@@ %.

Se recomienda relevar la altura y la posición exactas de @@OBSTACLES@@. Si resultaran más altos de @@HEIGHT_REVIEW@@ m sobre los módulos, conviene confirmar el diseño de los strings del @@SECTOR@@: estarían afectados @@AFFECTED_REVIEW@@ módulos, hasta el @@LAST_MODULE_REVIEW@@, y conviene que pertenezcan a strings con el mismo grado de sombra, o bien que se les asigne un MPPT propio. El diseño de continua (FV-MC-02, parte I) deberá considerar esta condición al agrupar en strings y en entradas MPPT los primeros módulos del @@SECTOR@@.

Los resultados no consideran los efectos de desajuste eléctrico por sombreado parcial; los módulos tienen diodos de bypass que limitan la pérdida a las subcadenas sombreadas.

# Referencias

- IEC 61853-2. *Photovoltaic module performance testing and energy rating – Spectral responsivity, incidence angle and module operating temperature measurements*.
- Duffie, J. A. y Beckman, W. A. *Solar Engineering of Thermal Processes*.
- ASHRAE 93-77. *Methods of Testing to Determine the Thermal Performance of Solar Collectors* (modelo de ángulo de incidencia).

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Disposición | Fila única de @@MODULE_COUNT@@ módulos, @@STRUCTURE_LENGTH@@ m |
| Altura de montaje | @@STRUCTURE_HEIGHT@@ m sobre el nivel del piso |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° desde el Norte hacia el Este |
| Obstáculos identificados | @@OBSTACLES_SUMMARY@@ |
| Modelo de incidencia | ASHRAE, b₀ = @@B0_PLAIN@@ |
| Pérdida por ángulo de incidencia | @@INCIDENCE_PCT@@ % |

## Anexo B - Evidencia gráfica

### Emplazamiento

![Imagen aérea de la zona de implantación, con la estructura existente y @@OBSTACLES_LOCATED@@](./assets/zona_de_implantacion.png)

### Sombras y pérdidas

![Trayectoria solar en los solsticios y en el equinoccio, y sectores de acimut ocupados por @@OBSTACLES@@](./assets/sun_path.png)

![Trayectoria solar vista desde el generador (cenit al centro, horizonte en el borde, Norte arriba) y sectores del cielo que ocultan @@OBSTACLES@@ hasta la elevación de su tope a la altura de diseño](./assets/horizon_polar.png)

![Pérdida anual de energía según la altura del tope de @@OBSTACLES@@ sobre los módulos](./assets/loss_vs_height.png)

![Resumen de las pérdidas geométricas y por sombras](./assets/loss_summary.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de sombras y pérdidas geométricas](./assets/shading_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $\alpha_s$ | Elevación solar | ° |
| $A_s$ | Acimut solar | ° |
| $\theta$ | Ángulo de incidencia sobre el módulo | ° |
| $b_0$ | Coeficiente del modelo ASHRAE | - |
| IAM | Modificador del ángulo de incidencia | - |
| $h$ | Altura del obstáculo sobre los módulos | m |
| $d$ | Distancia mínima libre de sombra | m |
