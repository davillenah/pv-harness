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
