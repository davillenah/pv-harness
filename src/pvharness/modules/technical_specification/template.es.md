<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Objeto

El presente pliego establece las especificaciones técnicas para la provisión, el montaje, el ensayo y la puesta en marcha de un sistema fotovoltaico de @@KWP@@ kWp para @@CLIENT@@, en @@SITE@@, @@LOCALITY@@, @@COUNTRY@@.

@@ISSUE_STATEMENT@@

# Alcance

El contratista debe:

- verificar en obra los datos de este pliego y de las memorias de cálculo;
- desarrollar la ingeniería de detalle y los planos de construcción;
- proveer los equipos, materiales y cables del listado de materiales y cables y todo accesorio necesario para el funcionamiento;
- montar, conectar, ensayar y poner en marcha el sistema;
- entregar la documentación conforme a obra y capacitar al personal de operación.

@@CLAUSE_SCOPE_EXCLUSIONS@@

# Normas aplicables

@@CLAUSE_STANDARDS@@

Ante diferencias entre documentos prevalece la exigencia más estricta, previa consulta por escrito.

# Condiciones del sitio y de diseño

| **Condición** | **Valor** |
|---|---|
| @@CLAUSE_STRUCTURE_LABEL@@ | @@LENGTH@@ m × @@WIDTH@@ m, a @@HEIGHT@@ m de altura |
| Inclinación y acimut del generador | @@TILT@@° y @@AZIMUTH@@° |
| Red de conexión | @@GRID@@ |
| Temperatura ambiente de diseño | @@AMBIENT_MIN@@ °C a @@AMBIENT_MAX@@ °C |
| Velocidad básica de viento y exposición | @@WIND_SPEED@@ m/s, categoría @@EXPOSURE@@ |
| Succión de diseño en el borde del campo, resistencia (servicio equivalente) | @@SUCTION_STRENGTH@@ kPa (@@SUCTION@@ kPa) |
| Levantamiento global sobre el generador, resistencia (servicio equivalente) | @@UPLIFT_STRENGTH@@ kN (@@UPLIFT@@ kN) |
| Presión global hacia abajo, resistencia (servicio equivalente) | @@DOWNFORCE_STRENGTH@@ kN (@@DOWNFORCE@@ kN) |

Las cargas de viento surgen de la memoria de acción del viento, según el reglamento citado en las normas aplicables, como envolvente de sus casos de coeficientes. Las de resistencia se combinan con factor 1,0; las de servicio equivalente sirven para comparar capacidades declaradas a ese nivel.

# Especificaciones de los equipos

## Módulos fotovoltaicos

Se requieren @@N@@ módulos de @@MODULE_POWER@@ Wp, tomando como referencia @@MODULE@@ o equivalente aprobado, con las certificaciones indicadas en las normas aplicables y ficha técnica oficial.

El oferente debe acreditar, para el esquema de fijación propuesto, una carga de ensayo posterior no menor que @@REAR_TEST@@ kPa, según la memoria de acción del viento. Un módulo o una fijación que no lo acredite no es aceptable.

## Inversores

@@CLAUSE_INVERTERS@@

## Circuitos de corriente continua

El generador se conecta en @@STRINGS@@ strings. El cable es solar unipolar de cobre, de @@DC_SECTION@@ mm² como mínimo, con doble aislación, resistente a la radiación ultravioleta y libre de halógenos, apto para la tensión máxima del sistema (tensión en vacío en frío de @@VOC_COLD@@ V). Los conectores de cada par deben ser de la misma marca y modelo.

## Circuitos de corriente alterna y tablero

@@CLAUSE_AC_CIRCUITS@@

El contratista debe determinar la corriente de cortocircuito disponible en cada punto de conexión, elegir poderes de corte no menores y verificar la selectividad con las protecciones aguas arriba. El valor de @@SHORT_CIRCUIT@@ kA de las memorias debe confirmarse.

## Interfaz con la red y medición

@@CLAUSE_GRID_INTERFACE@@

## Puesta a tierra y protección contra sobretensiones

El esquema de conexión es @@EARTHING@@. La resistencia de puesta a tierra no debe superar @@EARTH_LIMIT@@ Ω, @@EARTH_SOURCE@@. Todos los marcos, rieles y partes metálicas se conectan equipotencialmente. @@CLAUSE_SURGE@@

## Estructura de montaje

@@CLAUSE_MOUNTING@@

# Ejecución de la obra

@@CLAUSE_WORKS@@

# Ensayos y puesta en marcha

@@CLAUSE_TESTS@@

# Documentación a entregar

Planos y esquemas conforme a obra, memorias de cálculo actualizadas, fichas y certificados de los equipos, protocolos de ensayo, manuales de operación y mantenimiento y claves de acceso a la supervisión.

# Plazos y garantías

@@TABLE_TERMS@@

# Recepción

La recepción provisoria requiere los ensayos aprobados, la documentación completa y la capacitación realizada. La recepción definitiva se otorga al vencer la garantía de la obra, sin observaciones pendientes.

# Anexos

## Anexo A - Documentos que integran el pliego

@@CLAUSE_DOCUMENTS@@

## Anexo B - Condiciones abiertas antes de la emisión

@@LIST_CONDITIONS@@
