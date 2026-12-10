<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

La presente memoria modela el ajuste físico de cada módulo fotovoltaico candidato sobre @@CLAUSE_AVAILABLE_PLACE@@: para cada candidato y cada configuración de montaje determina cuántas filas y cuántos módulos por fila admite, el espacio que ocupa y si la configuración es admisible.

La memoria no elige ningún módulo. Sus medidas son el dato de entrada de la selección del módulo (FV-MC-02), que las combina con la verificación eléctrica y mecánica y con las reglas de elegibilidad.

# Datos de diseño

## Geometría disponible para implantación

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

## Configuraciones de montaje evaluadas

@@ROWS_ORIENTATIONS@@

## Módulos candidatos

| ID | Fabricante | Modelo | Tecnología | Potencia [Wp] | Longitud [mm] | Ancho [mm] | Espesor [mm] | Peso [kg] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|
@@ROWS_CANDIDATES@@

# Metodología general de cálculo

## Variables empleadas

| Símbolo | Descripción | Unidad |
|----------|-------------|---------|
| $L_{disp}$ | Longitud disponible | m |
| $W_{disp}$ | Ancho disponible | m |
| $L_m$ | Longitud del módulo | m |
| $W_m$ | Ancho del módulo | m |
| $g$ | Separación entre módulos | m |
| $\beta$ | Inclinación del plano de módulos | ° |
| $a_t$ | Lado transversal del módulo | m |
| $a_l$ | Lado longitudinal del módulo | m |
| $F$ | Cantidad de filas transversales | - |
| $F_{max}$ | Cantidad máxima de filas transversales | - |
| $v$ | Vuelo lateral por lado | m |
| $v_{max}$ | Vuelo lateral máximo admitido por lado | m |
| $N$ | Cantidad de módulos | - |
| $N_r$ | Módulos retirados manualmente | - |
| $L_{oc}$ | Longitud ocupada por la fila | m |
| $h_{min}$ | Holgura mínima en cada extremo | m |
| $n_c$, $n_p$ | Cortes de dilatación y pasos de mantenimiento | - |
| $P_{STC}$ | Potencia nominal del módulo | Wp |

# Desarrollo del cálculo

## Filas transversales y vuelo lateral

El lado transversal $a_t$ es $L_m$ en Portrait y $W_m$ en Landscape; el lado longitudinal $a_l$ es el restante. La cantidad de filas que admite el ancho disponible se determina con la proyección horizontal del lado transversal, permitiendo el vuelo lateral máximo adoptado.

@@CLAUSE_ROW_METHOD@@

$$
F = \min \left( F_{max},\; \left\lfloor \frac{W_{disp} + 2\,v_{max} + g}{a_t \cos\beta + g} \right\rfloor \right)
$$

El vuelo lateral resultante por lado es:

$$
v = \max \left( 0,\; \frac{F\,a_t \cos\beta + (F-1)\,g - W_{disp}}{2} \right)
$$

Cuando $F = 0$ la configuración no es admisible. Para este proyecto se adopta $F_{max} = @@MAX_ROWS@@$ y $v_{max} = @@MAX_OVERHANG@@$ m.

## Cantidad de módulos y potencia instalable

La fila se divide en tramos de riel separados por cortes de dilatación y pasos de mantenimiento. La longitud ocupada por una fila de $n$ módulos es:

$$
L_{oc}(n) = n\,a_l + (n-1)\,g + n_c\,(g_c - g) + n_p\,(w_p - g)
$$

donde $g_c$ es la separación en el corte y $w_p$ el ancho del paso. Los módulos por fila resultan del mayor $n$ que respeta la holgura en ambos extremos, y la cantidad total es:

$$
N = F \cdot \left( \max \{ n : L_{oc}(n) \le L_{disp} - 2\,h_{min} \} - N_r \right)
$$

La potencia de cada combinación es $P = N \cdot P_{STC} / 1000$ en kWp.

# Resultados

## Ajuste de cada candidato

Se modelaron @@CANDIDATE_COUNT@@ candidatos en @@ORIENTATION_COUNT@@ configuraciones, es decir @@COMBINATION_COUNT@@ combinaciones, de las cuales @@ADMISSIBLE_COUNT@@ son admisibles.

@@LIST_FIT@@

| ID | Configuración | Filas | Módulos por fila | Módulos | Potencia [kWp] | Admisible |
|------|------|------:|------:|------:|------:|------|
@@ROWS_FIT@@

## Medidas de cada combinación

| ID | Configuración | Paso entre filas [m] | Ancho proyectado [m] | Vuelo por lado [m] | Longitud ocupada [m] | Aprovechamiento [%] | Holgura en cada extremo [m] | Módulos retirados |
|------|------|------:|------:|------:|------:|------:|------:|------:|
@@ROWS_MEASURES@@

El aprovechamiento es la relación entre la longitud ocupada por la fila de módulos y la longitud disponible.

# Conclusiones

## Alcance del ajuste

La memoria entrega las medidas de ajuste de todos los candidatos y no selecciona ninguno: la elección del módulo corresponde a la memoria FV-MC-02, que parte de estas medidas.

# Referencias

- Catálogo de módulos candidatos del proyecto.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Longitud útil disponible | @@AVAILABLE_LENGTH@@ m |
| Ancho útil disponible | @@AVAILABLE_WIDTH@@ m |
| Inclinación del plano | @@TILT@@° |

## Anexo B - Evidencia gráfica

![Módulos que caben por candidato y configuración](./assets/modules_fitted.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Cantidad de módulos que caben en @@CLAUSE_AVAILABLE_PLACE@@, por candidato y configuración de montaje.
:::

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $F$ | Cantidad de filas transversales | - |
| $v$ | Vuelo lateral por lado | m |
| $L_{oc}$ | Longitud ocupada por la fila | m |
| $N$ | Cantidad de módulos | - |
