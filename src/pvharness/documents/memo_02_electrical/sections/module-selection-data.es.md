#### Geometría disponible para implantación

La geometría proviene de las bases de diseño (FV-MC-01) y es la misma con la que el ajuste físico midió el ajuste de cada candidato.

| Parámetro | Valor |
|------------|---------|
| Longitud útil disponible | @@AVAILABLE_LENGTH@@ m |
| Ancho útil disponible | @@AVAILABLE_WIDTH@@ m |
| Tipo de implantación | @@MOUNTING_TYPE@@ |
| Separación entre módulos | @@MODULE_GAP_MM@@ mm |
| Inclinación del plano (FV-MC-01) | @@TILT@@° |
| Vuelo lateral máximo admitido por lado | @@MAX_OVERHANG@@ m |
| Cantidad máxima de filas transversales | @@MAX_ROWS@@ |
| Holgura mínima en cada extremo | @@END_CLEARANCE_MIN@@ m |
| Longitud máxima de cada tramo de riel | @@RAIL_SEGMENT_MAX@@ m |
| Separación en corte de dilatación | @@EXPANSION_GAP_MM@@ mm |
| Pasos de mantenimiento | @@WALKWAY_COUNT@@ de @@WALKWAY_WIDTH@@ m |
| Módulos retirados manualmente | @@MANUAL_REMOVED_MODULES@@ |

#### Configuraciones de montaje evaluadas

@@ROWS_ORIENTATIONS@@

#### Requisitos de admisibilidad

| Requisito | Condición |
| :--- | :--- |
| Disponibilidad comercial | Verificable en @@MARKET@@ |
| Certificación @@CHECK_NAME_IEC61215@@ | Requerida |
| Certificación @@CHECK_NAME_IEC61730@@ | Requerida |
| Tensión máxima de sistema | Compatible con @@SYSTEM_VOLTAGE@@ V CC |
| Ficha técnica oficial | Disponible |
| Información dimensional | Disponible |

Un candidato es elegible cuando su disponibilidad comercial está verificada, cuenta con los datos eléctricos completos, admite la tensión de sistema requerida, tiene al menos una configuración geométrica admisible y no registra incumplimientos. Las certificaciones y fichas pendientes deberán obtenerse antes de la compra.

#### Módulos candidatos

| ID | Fabricante | Modelo | Tecnología | Potencia [Wp] | Longitud [mm] | Ancho [mm] | Espesor [mm] | Peso [kg] | Eficiencia [%] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|---------------:|
@@ROWS_CANDIDATES@@
