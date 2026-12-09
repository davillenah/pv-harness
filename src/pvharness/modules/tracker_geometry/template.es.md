<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

La presente memoria determina la geometría de los seguidores solares de un eje horizontal: el paso entre filas, la relación de cobertura del terreno, los módulos por seguidor, el campo que cabe en el terreno disponible y el ángulo de giro a lo largo de los días de diseño.

No calcula la energía producida, las cargas de viento ni la fundación: esas verificaciones corresponden a sus propias memorias y al fabricante del seguidor.

# Datos de diseño

| Parámetro | Valor |
|---|---|
| Latitud del sitio | @@LATITUDE@@° |
| Azimut del eje (desde el norte) | @@AXIS_AZIMUTH@@° |
| Inclinación del eje | @@AXIS_TILT@@° |
| Pendiente del terreno transversal al eje | @@CROSS_SLOPE@@° |
| Giro máximo a cada lado | @@MAX_ROTATION@@° |
| Orientación del módulo | @@ORIENTATION@@ |
| Módulos a lo ancho de la fila | @@MODULES_ACROSS@@ |
| Separación entre módulos | @@MODULE_GAP_MM@@ mm |
| Longitud del seguidor | @@TRACKER_LENGTH@@ m |
| Holgura en cada extremo | @@END_CLEARANCE@@ m |
| Corte para el accionamiento | @@DRIVE_GAP@@ m |
| Separación entre seguidores en la línea | @@TRACKER_GAP@@ m |
| Longitud disponible del terreno | @@AVAILABLE_LENGTH@@ m |
| Ancho disponible del terreno | @@AVAILABLE_WIDTH@@ m |

@@BACKTRACKING_CLAUSE@@

@@STOW_CLAUSE@@

@@WIND_CLAUSE@@

# Metodología general de cálculo

## Variables empleadas

| Símbolo | Descripción | Unidad |
|---|---|---|
| $W$ | Ancho del colector a través del eje | m |
| $p$ | Paso entre ejes | m |
| $GCR$ | Relación de cobertura del terreno | - |
| $\theta_z$, $\gamma_s$ | Cenit y azimut solares | ° |
| $\gamma_a$ | Azimut del eje | ° |
| $R$, $R_{bt}$ | Giro ideal y giro con backtracking | ° |

# Desarrollo del cálculo

El terreno es plano y el eje horizontal. La relación de cobertura del terreno es el cociente entre el ancho del colector y el paso entre ejes:

$$ GCR = \frac{W}{p} $$

El giro que apunta el módulo al sol, positivo en sentido horario visto desde el extremo del eje (con un eje de azimut 180° un giro positivo mira al oeste), es el de Marion y Dobos (NREL/TP-6A20-58891):

$$ R = \tan^{-1}\left[\tan\theta_z \, \sin(\gamma_s - \gamma_a)\right] $$

donde $\theta_z$ es el cenit solar, $\gamma_s$ el azimut solar y $\gamma_a$ el azimut del eje. Con backtracking, cuando $\cos R < GCR$ el giro se reduce a:

$$ R_{bt} = R - \mathrm{sgn}(R)\,\cos^{-1}\left(\frac{\cos R}{GCR}\right) $$

según la implementación de Anderson y Mikofski (NREL/TP-5K00-76626). El giro aplicado se limita a $\pm @@MAX_ROTATION@@$°.

# Resultados

## Geometría del campo

| Resultado | Valor |
|---|---|
| Ancho del colector $W$ | @@COLLECTOR_WIDTH@@ m |
| Paso entre ejes $p$ | @@PITCH@@ m |
| Relación de cobertura GCR | @@GCR@@ |
| Módulos por fila de seguidor | @@MODULES_PER_ROW@@ |
| Módulos por seguidor | @@MODULES_PER_TRACKER@@ |
| Seguidores por línea | @@TRACKERS_PER_LINE@@ |
| Líneas de seguidores | @@LINES@@ |
| Módulos del campo | @@MODULE_COUNT@@ |
| Potencia instalada [kWp] (módulos de @@MODULE_POWER@@ Wp) | @@DC_POWER@@ |

## Giro en los días de diseño

| Día | Declinación [°] | Hora solar desde el mediodía [h] | Giro ideal [°] | Giro aplicado [°] | Inclinación de la superficie [°] | Sombra entre filas [%] | Backtracking | Limitado |
|---|---:|---:|---:|---:|---:|---:|---|---|
@@ROWS_ROTATION@@

## Irradiación sobre el seguidor

Irradiación diaria media de cada mes sobre el plano de referencia del proyecto y sobre el seguidor, con el mismo modelo de transposición isótropo:

| Mes | Plano de referencia [kWh/m²·día] | Seguidor [kWh/m²·día] | Diferencia [%] |
|---|---:|---:|---:|
@@ROWS_IRRADIATION@@

La irradiación anual sobre el seguidor difiere en @@GAIN_PCT@@ % de la del plano de referencia. Es una irradiación sobre la superficie: no incluye pérdidas de sombra residual difusa ni de reflexión.

# Conclusiones

El campo de seguidores admite @@MODULE_COUNT@@ módulos, @@DC_POWER@@ kWp, con un paso de @@PITCH@@ m (GCR @@GCR@@). Las cargas de viento, la posición de protección y la fundación deben verificarse con el fabricante del seguidor y un ingeniero habilitado antes de cualquier decisión de compra o construcción.

# Referencias

- Marion, W. y Dobos, A. Rotation Angle for the Optimum Tracking of One-Axis Trackers. NREL/TP-6A20-58891.
- Anderson, K. y Mikofski, M. Slope-Aware Backtracking for Single-Axis Trackers. NREL/TP-5K00-76626.
- IEC 62817 - Photovoltaic systems - Design qualification of solar trackers.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Latitud | @@LATITUDE@@° |
| Azimut del eje | @@AXIS_AZIMUTH@@° |
| Giro máximo | @@MAX_ROTATION@@° |
| Relación de cobertura | @@GCR@@ |

## Anexo B - Evidencia gráfica

![Tracker rotation](./assets/tracker_rotation.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Giro aplicado del seguidor en los días de diseño.
:::
