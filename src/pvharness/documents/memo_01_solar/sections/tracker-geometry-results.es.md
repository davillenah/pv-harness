### Geometría del campo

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

### Giro en los días de diseño

| Día | Declinación [°] | Hora solar desde el mediodía [h] | Giro ideal [°] | Giro aplicado [°] | Inclinación de la superficie [°] | Sombra entre filas [%] | Backtracking | Limitado |
|---|---:|---:|---:|---:|---:|---:|---|---|
@@ROWS_ROTATION@@

### Irradiación sobre el seguidor

Irradiación diaria media de cada mes sobre el plano de referencia del proyecto y sobre el seguidor, con el mismo modelo de transposición isótropo:

| Mes | Plano de referencia [kWh/m²·día] | Seguidor [kWh/m²·día] | Diferencia [%] |
|---|---:|---:|---:|
@@ROWS_IRRADIATION@@

La irradiación anual sobre el seguidor difiere en @@GAIN_PCT@@ % de la del plano de referencia. Es una irradiación sobre la superficie: no incluye pérdidas de sombra residual difusa ni de reflexión.
