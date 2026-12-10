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
