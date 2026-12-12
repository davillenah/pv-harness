<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto definir la implantación del generador fotovoltaico: la cantidad de módulos que caben, la potencia pico resultante y la geometría del campo en planta.

@@CLAUSE_SIZING_BASIS@@

La disposición de los módulos depende de la inclinación y del acimut definidos en la memoria FV-MC-01 y de las medidas del módulo adoptado en la memoria FV-MC-02. @@CLAUSE_WIND_TILT_INPUT@@

@@CLAUSE_RESULT_INTRO@@ @@CLAUSE_RESULT_CONSUMERS@@

# Datos de diseño

@@CLAUSE_DATA_INTRO@@

@@CLAUSE_AVAILABLE_HEADING@@

| **Parámetro** | **Valor** | **Origen** |
|---|---|---|
@@CLAUSE_AVAILABLE_ROWS@@
| Acimut del generador | @@AZIMUTH@@° (N→E) | FV-MC-01 |
| Inclinación de partida | @@TILT@@° | FV-MC-01 |
| Separación entre módulos | @@MODULE_GAP_MM@@ mm | Criterio de proyecto |

## Módulo adoptado

El módulo es el adoptado en FV-MC-02: @@MODULE_MODEL@@, de @@MODULE_POWER@@ Wp y @@MODULE_LENGTH_MM@@ × @@MODULE_WIDTH_MM@@ mm.

# Metodología general de cálculo

@@CLAUSE_METHOD_GOAL@@

## Objetivo de la metodología

@@CLAUSE_METHOD_OBJECTIVE@@

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la implantación del generador](./assets/layout_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la implantación del generador.
:::

Cada etapa utiliza los resultados de la anterior: la geometría de cada disposición determina la cantidad de módulos y, con ella, la potencia pico.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
@@CLAUSE_VARIABLE_SIZES@@
| $g$ | Separación entre módulos | m |
| $\beta$ | Inclinación del generador | ° |
| $N_{m}$ | Cantidad de módulos | - |
| $P_{pico}$ | Potencia pico del generador | kWp |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
@@CLAUSE_MODEL_ROW@@
| Proyección horizontal | Ancho ocupado transversalmente y vuelo |

La separación entre módulos y la inclinación son datos de proyecto@@CLAUSE_WIND_TILT_CHECK@@

## Formulación de los cálculos

### Disposición de los módulos

@@CLAUSE_ARRANGEMENT@@

$$ N_{m} = \left\lfloor \frac{L + g}{l_{\parallel} + g} \right\rfloor $$

@@CLAUSE_ARRANGEMENT_LIMIT@@

@@CLAUSE_TRANSVERSE@@

@@CLAUSE_DEPTH_FORMULA@@

@@CLAUSE_OVERHANG@@

$$ v = \max\left(0, \frac{B_{proy} - W}{2}\right) $$

## Alcance de la metodología

La presente memoria define la implantación y la potencia pico del generador. No comprende:

- la verificación del viento y de la inclinación;
- el cálculo de sombras;
- la selección de inversores;
- la estimación de la producción.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Comparación de disposiciones

Se comparan tres disposiciones, con inclinación $\beta = @@TILT@@^\circ$ hacia el acimut de @@AZIMUTH@@°. Las opciones A y B emplean el módulo adoptado en FV-MC-02; la opción C se incluye como referencia con un módulo de menor formato.

| **Op.** | **Módulo** | **Disposición** | **N°** | **kWp** | **Ancho proyectado [m]** | **Vuelo por lado [m]** | **Área módulos [m²]** | **Efic. [%]** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_OPTIONS@@

- **Opción A (apaisada):** presenta un vuelo de @@LANDSCAPE_OVERHANG@@ m por lado sobre el ancho de @@AVAILABLE_WIDTH@@ m, con la menor superficie expuesta al viento, y alcanza el @@LANDSCAPE_SHARE_PCT@@ % de la potencia de la opción B.
- **Opción B (vertical):** presenta un vuelo de @@PORTRAIT_OVERHANG@@ m por lado.
- **Opción C (vertical, módulo menor):** vuelo de @@REFERENCE_OVERHANG@@ m por lado y @@REFERENCE_KWP@@ kWp.

![@@CLAUSE_PLAN_CAPTION@@](./assets/pv_field_plan.png){ width=90% }

::: {custom-style="Anexo"}
Figura 2. @@CLAUSE_PLAN_CAPTION@@.
:::

> **Nota.** El vuelo lateral corresponde al módulo en posición @@ADOPTED_ORIENTATION@@ sobre @@CLAUSE_WIDTH_BASIS@@. @@CLAUSE_WIND_EDGES@@

## Disposición adoptada

Se adopta la **Opción @@ADOPTED_OPTION@@**, correspondiente a la disposición que instala más potencia con el módulo adoptado en FV-MC-02: @@ADOPTED_COUNT@@ módulos de @@MODULE_POWER@@ Wp en disposición @@ADOPTED_ORIENTATION@@, **@@ADOPTED_KWP@@ kWp**@@CLAUSE_ADOPTED_SCOPE@@.

| **Parámetro** | **Valor** |
|---|---|
| Cantidad de módulos | @@ADOPTED_COUNT@@ |
| Potencia pico | @@ADOPTED_KWP@@ kWp |
| Paso entre módulos | @@ADOPTED_PITCH_MM@@ mm |
| Longitud ocupada | @@ADOPTED_OCCUPIED@@ m de @@AVAILABLE_LENGTH@@ m |
| Tramos de riel | @@ADOPTED_SEGMENTS@@ |
| Cortes de dilatación | @@ADOPTED_BREAKS@@ |
| Pasos de mantenimiento | @@ADOPTED_WALKWAYS@@ |
| Longitud libre en cada extremo | @@ADOPTED_END_CLEARANCE@@ m |
| Ancho proyectado | @@ADOPTED_PROJECTED_WIDTH@@ m |
| Vuelo por lado | @@ADOPTED_OVERHANG@@ m |
| Elevación del borde alto sobre el bajo | @@ADOPTED_RISE@@ m |
| Superficie de módulos | @@ADOPTED_AREA@@ m² |

@@CLAUSE_WIND_OVERHANG@@

## Áreas de implantación

@@TABLE_AREAS@@

# Resultados

## Resumen

| **Resultado** | **Valor** |
|---|---|
| Cantidad de módulos | @@TOTAL_COUNT@@ |
| Potencia pico | @@TOTAL_KWP@@ kWp |
| Acimut / inclinación de partida | @@AZIMUTH@@° / @@TILT@@° |

# Conclusiones

La implantación adoptada aloja @@TOTAL_COUNT@@ módulos de @@MODULE_POWER@@ Wp, con una potencia pico de **@@TOTAL_KWP@@ kWp**, distribuidos según la tabla de áreas. Esta potencia es el dato de partida de las memorias siguientes.

@@CLAUSE_WIND_PENDING@@

# Referencias

- FV-MC-01 Estudio del Recurso Solar.
- FV-MC-01 Bases de Diseño.
- FV-MC-02 Selección de los Módulos Fotovoltaicos.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Latitud / longitud | @@LATITUDE@@° / @@LONGITUDE@@° |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° desde el Norte hacia el Este |
@@CLAUSE_ANNEX_AREA@@
| Módulo | @@MODULE_POWER@@ Wp, @@MODULE_SIZE_MM@@ mm |
| Disposición adoptada | @@ADOPTED_OPTION@@: @@ADOPTED_COUNT@@ módulos en disposición @@ADOPTED_ORIENTATION@@, @@ADOPTED_KWP@@ kWp |

## Anexo B - Evidencia gráfica

### Disposición del campo

![@@CLAUSE_PLAN_CAPTION@@](./assets/pv_field_plan.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la implantación del generador](./assets/layout_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
@@CLAUSE_ANNEX_VARIABLES@@
| $N_{m}$ | Cantidad de módulos | - |
| $P_{pico}$ | Potencia pico | kWp |
| $\beta$ | Inclinación | ° |
