<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto determinar la acción del viento sobre el generador fotovoltaico y entregar al ingeniero estructural, a cargo de la estructura existente, las cargas que ésta deberá resistir, junto con criterios para la fijación de los módulos.

El generador se instala a @@STRUCTURE_HEIGHT@@ m de altura, sobre una estructura abierta de @@STRUCTURE_LENGTH@@ m de longitud, con módulos de poca inclinación. En estas condiciones el viento actúa tanto como presión como succión, y la succión, que tiende a levantar los módulos, suele ser la acción dominante. Su magnitud no es uniforme: crece en los bordes y esquinas del campo, donde el flujo de aire se separa y genera picos locales de presión.

La verificación de la estructura de soporte existente y de sus fundaciones no forma parte de la presente memoria. Sí corresponde calcular la acción del viento sobre el generador, ya que es una consecuencia directa de la instalación proyectada y condiciona la elección del módulo y de su sistema de fijación.

El resultado final del estudio son las presiones de diseño por zona, las resultantes globales, las reacciones en los soportes y las recomendaciones para la fijación y el anclaje.

# Datos de diseño

Los parámetros de viento se adoptan del reglamento CIRSOC 102-25 para el emplazamiento, y la geometría del generador proviene de las memorias anteriores.

## Geometría del generador

| **Parámetro** | **Valor** |
|---|---|
| Longitud del generador | @@STRUCTURE_LENGTH@@ m (@@MODULE_COUNT@@ módulos en una fila) |
| Disposición de módulos | @@ORIENTATION_DETAIL@@ |
| Ancho del plano sobre la pendiente ($W$) | @@CHORD@@ m |
| Ancho proyectado en planta | @@PROJECTED_WIDTH@@ m |
| Inclinación ($\theta$) | @@TILT@@° hacia el acimut @@AZIMUTH@@° (FV-MC-01) |
| Voladizo del módulo respecto de la estructura | @@OVERHANG@@ m por lado |
| Altura de la estructura | @@STRUCTURE_HEIGHT@@ m (altura media del plano de módulos adoptada: @@MEAN_HEIGHT@@ m) |
| Superficie total de módulos | @@TOTAL_AREA@@ m² |
| Peso del módulo (@@MODULE_MODEL@@) | @@MODULE_WEIGHT@@ kg |
| Peso propio total (módulos + rieles y grampas) | @@DEAD_KPA@@ kPa = @@DEAD_KN@@ kN |

## Parámetros de viento (CIRSOC 102-25)

| **Parámetro** | **Valor** | **Referencia** |
|---|---|---|
| Categoría de riesgo | @@RISK_CATEGORY@@ | Tabla 1.14-1, a confirmar con el cliente |
| Velocidad básica ($V$) | @@BASIC_SPEED@@ m/s | @@SPEED_SOURCE@@ |
| Categoría de exposición | @@EXPOSURE@@ | @@EXPOSURE_SOURCE@@ |
| Coeficiente de exposición ($K_z$) | @@KZ@@ | Tabla 1.13-1, interpolado a $z = @@MEAN_HEIGHT@@$ m |
| Factor topográfico ($K_{zt}$) | @@TOPOGRAPHY_FACTOR@@ | @@TOPOGRAPHY_SOURCE@@ |
| Factor de direccionalidad ($K_d$) | @@DIRECTIONALITY_FACTOR@@ | Tabla 1.6-1 |
| Factor de altitud ($K_e$) | @@ALTITUDE_FACTOR@@ | Tabla 1.12-1, para @@ALTITUDE@@ m sobre el nivel del mar |
| Factor de efecto de ráfaga ($G$) | @@GUST_FACTOR@@ | Art. 1.9.4 |

Las velocidades de esta edición corresponden a la categoría de riesgo y producen presiones de **nivel de resistencia**, que se combinan con factor 1,0. Para comparar con las capacidades de servicio del equipamiento se informan además presiones **de servicio equivalentes**, iguales a las de resistencia divididas por @@SERVICE_DIVISOR@@. Esta conversión es un criterio de cálculo adoptado, que debe aceptar el profesional responsable.

@@SPEED_NOTE@@

# Metodología general de cálculo

La acción del viento sobre una instalación fotovoltaica de baja inclinación se determina a partir de la presión dinámica en la altura de la cubierta y de coeficientes de presión que dependen de la geometría y de la zona del campo.

## Objetivo de la metodología

La metodología aplica el reglamento CIRSOC 102-25 (artículos 2.4.3 y 5.5) para determinar las presiones netas de diseño sobre el generador, tratado como una cubierta aislada de una sola agua.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la acción del viento](./assets/wind_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la acción del viento.
:::

La presión dinámica se combina con los coeficientes de presión para obtener las presiones por zona, de las que se derivan las resultantes globales y las reacciones en los soportes.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $V$ | Velocidad básica del viento | m/s |
| $K_z$ | Coeficiente de exposición de presión dinámica | - |
| $K_{zt}$ | Factor topográfico | - |
| $K_d$ | Factor de direccionalidad | - |
| $K_e$ | Factor de altitud | - |
| $q_h$ | Presión dinámica a la altura de la cubierta | N/m² |
| $G$ | Factor de efecto de ráfaga | - |
| $C_{N}$ | Coeficiente de presión neta | - |
| $p$ | Presión neta de diseño | kPa |
| $\theta$ | Inclinación del generador | ° |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| CIRSOC 102-25, ecuación 1.13-1 | Presión dinámica |
| CIRSOC 102-25, Figura 2.4-4 | Sistema principal resistente: coeficientes globales |
| CIRSOC 102-25, Figura 5.5-1 | Componentes y revestimientos: coeficientes locales |
| Flujo libre y flujo obstruido | Envolvente de presiones y succiones |
| CIRSOC 102-25, Tabla 2.4-1 | Fuerzas de fricción |

La presión neta resulta del producto de la presión dinámica, el factor de ráfaga y el coeficiente de presión neta correspondiente a cada zona.

## Formulación de los cálculos

### Presión dinámica

$$ q_h = 0{,}613 \cdot K_z \cdot K_{zt} \cdot K_d \cdot K_e \cdot V^2 \quad [N/m^2] $$

$$ q_h = 0{,}613 \cdot @@KZ@@ \cdot @@TOPOGRAPHY_FACTOR@@ \cdot @@DIRECTIONALITY_FACTOR@@ \cdot @@ALTITUDE_FACTOR@@ \cdot @@BASIC_SPEED_SHORT@@^2 = @@QH@@\;N/m^2 = @@QH_KPA@@\;kPa $$

### Presión neta sobre el generador

El Reglamento CIRSOC 102 no contiene un procedimiento específico para generadores fotovoltaicos. Dado que el campo de módulos es un plano único, inclinado y con flujo libre en la cara inferior, se lo asimila a una **cubierta aislada de una sola agua**, cuyos coeficientes de presión neta ya incluyen el efecto combinado de la cara superior e inferior:

$$ p = q_h \cdot G \cdot C_{N} \quad [N/m^2] $$

Siendo $C_{N} > 0$ una presión hacia abajo y $C_{N} < 0$ una succión (levantamiento). Los coeficientes dependen del bloqueo bajo el plano:

- flujo libre: bloqueo igual o menor que el 50 %;
- flujo obstruido: bloqueo mayor que el 50 %.

@@UNDER_STRUCTURE_USE@@, por lo que se adopta la envolvente de ambas condiciones. Los coeficientes **globales** (Figura 2.4-4, vientos a 0° y 180°, casos A y B, promedio de las mitades de barlovento y sotavento) se utilizan para las estructuras que soportan el generador. Los **locales** (Figura 5.5-1) se utilizan para módulos, rieles y grampas, con un ancho de zona $a = @@ZONE_WIDTH@@$ m: zona A es la zona 1 de la figura para el área de un módulo, zona B las zonas 2 y 3 para el área de un módulo, y zona C la zona 3 para el área de una grampa.

## Rango de validez

Las Figuras 2.4-4 y 5.5-1 son válidas para $@@RATIO_LOW@@ \leq h/L \leq @@RATIO_HIGH@@$. @@RANGE_NOTE@@

![Esquema de la sección del generador con la acción del viento](./assets/wind_section.png){ width=65% }

::: {custom-style="Anexo"}
Figura 2. Esquema de la sección del generador con la acción del viento.
:::

## Alcance de la metodología

La presente memoria determina las acciones del viento sobre el generador y las cargas que éste transmite a la estructura.

- la verificación de la estructura existente;
- el diseño de las fundaciones;
- el análisis sísmico;
- la verificación a fatiga.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Coeficientes y presiones para $\theta = @@TILT@@^\circ$

| **Zona** | **$C_{N}$ máx.** | **$C_{N}$ mín. (libre)** | **$C_{N}$ mín. (obstruido)** | **$p$ hacia abajo de servicio [kPa]** | **$p$ succión envolvente de servicio [kPa]** |
|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_ZONES@@

Presión dinámica de resistencia: $q_h \cdot G = @@QH_G@@$ kPa; las presiones de la tabla son las de servicio equivalentes. La zona B afecta los bordes del generador (franjas perimetrales y módulos extremos) y la zona C a las fijaciones ubicadas en la franja de borde, donde la succión alcanza @@SUCTION_FASTENER@@ kPa.

![Presiones netas de diseño por zona del campo](./assets/zone_pressures.png){ width=80% }

::: {custom-style="Anexo"}
Figura 3. Presiones netas de diseño por zona del campo.
:::

La succión crece desde el interior del campo hacia los bordes. En la zona de borde alcanza @@SUCTION_EDGE@@ kPa, frente a @@SUCTION_INTERIOR@@ kPa en el interior.

# Resultados

## Resultantes para el Ingeniero Estructural

Cargas globales sobre el generador completo (superficie @@TOTAL_AREA_ROUNDED@@ m²):

| **Concepto** | **Resistencia (W)** | **Servicio equivalente** |
|---|---|---|
| Peso propio (D) | – | @@DEAD_KN@@ kN (@@DEAD_LINE@@ kN/m de estructura) |
| Viento hacia abajo (W↓), global | @@DOWN_KN_W@@ kN | @@DOWN_KN@@ kN (@@DOWN_LINE@@ kN/m) |
| Viento de succión (W↑), global, flujo obstruido | @@UPLIFT_KN_W@@ kN | @@UPLIFT_KN@@ kN (@@UPLIFT_LINE@@ kN/m) |
| Viento de succión (W↑), global, flujo libre | @@UPLIFT_OPEN_KN_W@@ kN | @@UPLIFT_OPEN_KN@@ kN |
| Componente horizontal por presión normal (caso más desfavorable) | @@HORIZONTAL_KN_W@@ kN | @@HORIZONTAL_KN@@ kN |
| Carga mínima sobre la proyección vertical (art. 2.1.5) | @@MINIMUM_KN_W@@ kN | @@MINIMUM_KN@@ kN |
| Empuje por fricción ($C_f = @@FRICTION_COEF@@$, Tabla 2.4-1, @@FRICTION_SURFACES@@ caras) | @@FRICTION_KN_W@@ kN | @@FRICTION_KN@@ kN |
| Momento de vuelco por metro de estructura | @@OVERTURNING_W@@ kN·m | @@OVERTURNING@@ kN·m |

El momento de vuelco surge de la diferencia entre las mitades de barlovento y sotavento en el caso más desfavorable (@@MOMENT_CASE@@: $C_{NW} = @@CN_WINDWARD@@$, $C_{NL} = @@CN_LEEWARD@@$), con una excentricidad equivalente de @@ECCENTRICITY@@ m respecto del eje del plano.

La succión global (@@UPLIFT_KN@@ kN de servicio) se compara con el peso propio (@@DEAD_KN@@ kN): el generador, en conjunto con sus soportes, **trabaja a tracción neta** bajo viento y es la fijación a la estructura existente la que debe equilibrar la diferencia. El Ingeniero Estructural deberá combinar las cargas **de resistencia** con las combinaciones del Apéndice B del CIRSOC 102-25 (por ejemplo, $1{,}2D + 1{,}0W$ y $0{,}9D + 1{,}0W_{\uparrow}$) y verificar tanto la succión como la presión hacia abajo sobre la estructura existente.

![Levantamiento global por viento frente al peso propio del generador](./assets/uplift_vs_weight.png){ width=65% }

::: {custom-style="Anexo"}
Figura 4. Levantamiento global por viento frente al peso propio del generador.
:::

> **Nota.** El peso propio del generador equilibra solo una fracción del levantamiento por viento. La diferencia debe ser resistida por el anclaje a la estructura existente, cuya verificación está a cargo del ingeniero estructural.

## Reacciones en los soportes

Cada fila de módulos se apoya sobre dos rieles continuos paralelos al eje de la estructura, ubicados a 1/4 de la longitud del módulo desde cada extremo (zona de grampeo habitual de los fabricantes, ≈ @@RAIL_INSET@@ m del borde). Cada riel tiene un ancho tributario de @@TRIBUTARY@@ m. Se muestran las reacciones **de resistencia (W) por riel y por apoyo** para distintos espaciamientos $s$ de las vigas transversales de la estructura existente (continuidad @@CONTINUITY@@):

| **$s$ [m]** | **Succión interior (zona A) [kN]** | **Succión borde (zona B) [kN]** | **Presión interior (zona A) [kN]** | **Presión borde (zona B) [kN]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_REACTIONS@@

Los rieles se ubican a ±@@RAIL_HALF_SPACING@@ m del eje de la estructura, frente a ±@@HALF_STRUCTURE_WIDTH@@ m disponibles; la parte de los módulos que sobresale de los rieles (@@RAIL_INSET@@ m, igual a 1/4 de su longitud) queda en voladizo, con @@OVERHANG@@ m más allá del borde de la estructura.

## Verificación frente a la capacidad del módulo

Esta es la verificación diferida en la memoria FV-MC-02. El módulo adoptado (@@MODULE_MODEL@@) informa una carga de ensayo posterior de @@REAR_TEST_PA@@ Pa y frontal de @@FRONT_TEST_PA@@ Pa. Según IEC 61215, con factor de seguridad @@SAFETY_FACTOR@@, equivalen a cargas de diseño de @@REAR_DESIGN_PA@@ Pa y @@FRONT_DESIGN_PA@@ Pa, con grampeo en la zona de 1/4 de la longitud. Esta interpretación debe confirmarse con la ficha del fabricante.

| **Condición** | **Presión de servicio equivalente [kPa]** | **Capacidad de diseño [kPa]** | **Resultado** |
|---|---|---|---|
@@ROWS_CHECK@@

@@VERDICT_TEXT@@

![Succión de diseño por zona frente a la capacidad de diseño posterior del módulo](./assets/capacity_vs_suction.png){ width=75% }

::: {custom-style="Anexo"}
Figura 5. Succión de diseño por zona frente a la capacidad de diseño posterior del módulo.
:::

## Sensibilidad a la inclinación

| **$\theta$ [°]** | **Succión global [kPa]** | **Presión global [kPa]** | **Succión local máx. [kPa]** | **Presión local máx. [kPa]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_TILT@@

Las cargas de viento tienden a crecer con la inclinación. @@TILT_DECISION@@

## Sensibilidad a la categoría de exposición

| **Exposición** | **$q_h$ [kN/m²]** |
|:---:|:---:|
@@ROWS_EXPOSURE@@

Se adopta la categoría @@EXPOSURE@@ porque el predio presenta grandes extensiones abiertas (ver emplazamiento).

# Recomendaciones de soportes, anclajes y fijaciones

## Esquema recomendado

| **Elemento** | **Recomendación** |
|---|---|
| Rieles | Dos rieles continuos por fila de módulos, de aluminio 6005-T6 (perfil ≥ 40 × 80 mm) o acero galvanizado en caliente, ubicados a 1/4 de la longitud del módulo. Longitud de tramo entre apoyos ≤ 2,3 m (2 módulos) |
| Apoyo sobre la estructura | Sobre las vigas transversales existentes, mediante **abrazaderas de viga** (beam clamps) o bulones en U galvanizados, **sin soldar ni perforar** la estructura existente; el espaciamiento y la capacidad de cada apoyo los define el Ingeniero Estructural |
| Si se autoriza perforar | Bulones M12 clase 8.8 galvanizados en caliente, con arandelas y contratuercas (o arandelas de bloqueo) |
| Grampas de módulo | 4 grampas por módulo (2 por lado largo), en la zona de 1/4 de la longitud; grampas intermedias y de extremo de aluminio anodizado, tornillería de acero inoxidable A2-70/A4-70; par de apriete según el fabricante del módulo |
| Corrosión galvánica | Separadores dieléctricos (EPDM) entre aluminio y acero galvanizado; no mezclar tornillería zincada con grampas de aluminio |
| Antiaflojamiento | Contratuerca con inserto de nailon o arandelas de bloqueo, y marcado de torque con pintura indicadora |
| Dilatación | Juntas de dilatación en los rieles cada 12–15 m (dilatación del aluminio ≈ 1,4 mm/m para ΔT = 60 K); la estructura existente de @@STRUCTURE_LENGTH@@ m puede requerir juntas propias |
| Retención secundaria | Por la altura de @@STRUCTURE_HEIGHT@@ m sobre una zona de circulación, prever retención secundaria (clips o cintas de acero inoxidable) en los módulos perimetrales y en los extremos |
| Puesta a tierra | Continuidad eléctrica de los rieles con puentes en las juntas y conexión a la malla de PAT |
| Cableado | Bandeja metálica o abrazaderas UV bajo los módulos, evitando que los cables actúen como velas; @@EXISTING_CABLING@@ |

## Criterios de montaje y mantenimiento

- Los módulos de borde (primeros y últimos de la fila y franja perimetral) se grampean con el esquema de cargas altas del fabricante.
- Reapriete de toda la tornillería a los 30 y 90 días, y luego anualmente; inspección visual después de cualquier tormenta con ráfagas superiores a 25 m/s.
- Los apoyos se dimensionan para la succión (tracción neta), no para el peso propio.
- Ningún componente de fijación debe depender de la fricción ni del peso propio del módulo.

# Conclusiones

La presión dinámica de diseño, de resistencia, es $q_h = @@QH_KPA_SHORT@@$ kPa. Con $\theta = @@TILT@@^\circ$ la succión envolvente de servicio equivalente alcanza @@SUCTION_EDGE@@ kPa en los bordes, @@SUCTION_INTERIOR@@ kPa en el interior y @@SUCTION_GLOBAL@@ kPa como valor global; la succión total sobre el generador es de @@UPLIFT_KN@@ kN y su peso propio de @@DEAD_KN@@ kN.

Las fijaciones y la estructura existente deberán resistir tracción neta. @@CONCLUSION_TEXT@@

Puntos para resolver:

- confirmar la velocidad básica para el emplazamiento en el mapa de la Figura 1.5-1 y la categoría de riesgo con el cliente;
- resolver la validez de las figuras para esta geometría (relación $h/L = @@HEIGHT_RATIO@@$);
- confirmar el peso y la capacidad mecánica del módulo con el fabricante;
- verificación de la estructura, su fundación y los apoyos por el Ingeniero Estructural;
- considerar un ensayo en túnel de viento o simulación CFD si el resultado de la verificación lo justifica.

# Referencias

- Reglamento CIRSOC 102-25. *Reglamento Argentino de Acción del Viento sobre las Construcciones*. INTI-CIRSOC. Capítulos 1, 2 y 5 y Apéndice B.
- Reglamento CIRSOC 301. *Estructuras de acero para edificios*.
- IEC 61215. *Terrestrial photovoltaic (PV) modules – Design qualification and type approval*.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Velocidad básica del viento | @@BASIC_SPEED_SHORT@@ m/s |
| Exposición / categoría de riesgo | @@EXPOSURE@@ / @@RISK_CATEGORY@@ |
| Altura de la cubierta | @@MEAN_HEIGHT@@ m |
| Inclinación | @@TILT@@° |
| Superficie del generador | @@TOTAL_AREA@@ m² |
| Peso propio | @@DEAD_KN@@ kN |
| Levantamiento global | @@UPLIFT_KN@@ kN |

## Anexo B - Evidencia gráfica

### Presiones y esfuerzos

![Presiones netas de diseño por zona del campo](./assets/zone_pressures.png)

![Levantamiento global por viento frente al peso propio del generador](./assets/uplift_vs_weight.png)

![Succión de diseño por zona frente a la capacidad de diseño posterior del módulo](./assets/capacity_vs_suction.png)

### Esquema de acciones

![Esquema de la sección del generador con la acción del viento](./assets/wind_section.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la acción del viento](./assets/wind_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $V$ | Velocidad básica del viento | m/s |
| $K_z$ | Coeficiente de exposición | - |
| $q_h$ | Presión dinámica | N/m² |
| $G$ | Factor de ráfaga | - |
| $p$ | Presión neta de diseño | kPa |
| $\theta$ | Inclinación del generador | ° |
