<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

La presente memoria fija las bases de diseño del proyecto: @@CLAUSE_AVAILABLE_PLACE@@ para implantar el generador y las condiciones que los estudios siguientes deben cumplir. No calcula nada: valida los datos y los pone a disposición de cada memoria.

# Datos de diseño

@@CLAUSE_AVAILABLE_HEADING@@

| Parámetro | Valor |
|---|---|
| Longitud útil disponible | @@AVAILABLE_LENGTH@@ m |
| Ancho útil disponible | @@AVAILABLE_WIDTH@@ m |
| Tipo de implantación | @@MOUNTING_TYPE@@ |
| Separación entre módulos | @@MODULE_GAP_MM@@ mm |
| Vuelo lateral máximo admitido por lado | @@MAX_OVERHANG@@ m |
| Cantidad máxima de filas transversales | @@MAX_ROWS@@ |
| Módulos retirados manualmente | @@MANUAL_REMOVED_MODULES@@ |
@@CLAUSE_EXTENT_ROWS@@
| Pasos de mantenimiento | @@WALKWAY_COUNT@@ de @@WALKWAY_WIDTH@@ m |

@@ROW_SPACING@@

## Condiciones de diseño

| Parámetro | Valor |
|---|---|
| Temperatura ambiente máxima | @@AMBIENT_MAX@@ °C |
| Temperatura ambiente mínima | @@AMBIENT_MIN@@ °C |
| Irradiancia de diseño | @@IRRADIANCE@@ W/m² |
| Irradiancia pico | @@PEAK_IRRADIANCE@@ W/m² |
| Factor de corriente de diseño | @@CURRENT_FACTOR@@ |
| Temperatura de celda en frío | @@COLD_CELL@@ °C |
| Tensión de sistema | @@SYSTEM_VOLTAGE@@ V CC |
| Tensión alternativa | @@ALT_VOLTAGE@@ V CC |
| Factor de seguridad de cargas | @@SAFETY_FACTOR@@ |
| Margen de $V_{oc}$ por irradiancia | @@VOC_MARGIN@@ % |@@EQUIPMENT_LIMIT@@
| Cargas de diseño frontal y posterior | @@DESIGN_LOAD_FRONT@@ Pa y @@DESIGN_LOAD_REAR@@ Pa |
| Modelo de temperatura de celda | @@THERMAL_MODEL@@ |
| Velocidad de viento del modelo térmico | @@WIND_SPEED@@ m/s |
| Sobrecalentamiento por el montaje | @@MOUNTING_RISE@@ °C |
| Condiciones de la prueba NMOT | @@NMOT_AMBIENT@@ °C y @@NMOT_IRRADIANCE@@ W/m² |
| Temperatura de celda de referencia | @@STC_CELL@@ °C |

## Carga y red

| Parámetro | Valor |
|---|---|
| País | @@COUNTRY@@ |
| Carga | @@LOAD_NAME@@, @@LOAD_POWER@@ kW |
| Tensión de línea de la red | @@LINE_VOLTAGE@@ V |

Requisito de conexión: @@GRID_REQUIREMENT@@. Especificación: @@GRID_SPEC@@.

# Metodología general de cálculo

Esta memoria no aplica un método de cálculo. Cada dato se valida contra su rango admisible y se publica sin modificar; los estudios que lo usan (selección de módulo, implantación, @@CLAUSE_WIND_STUDY@@sombras, diseño eléctrico) lo leen de aquí y no lo repiten.

# Desarrollo del cálculo

No hay cálculo: los valores de la sección de datos de diseño son los que reciben las memorias siguientes.

# Resultados

Los datos de la estructura y las condiciones de diseño quedan publicados como bases comunes del proyecto.

# Conclusiones

Una modificación de estos datos obliga a recalcular las memorias que los leen, en el orden de sus dependencias.

# Referencias

- Datos suministrados por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
