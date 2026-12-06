<!--
Analiza lo siguiente buscando contraindicaciones, contradicciones, duplicados, redundancias.

Optimalizo para que cada item/seccion, responda exactamente una funcionalidad.

El documento es para Seleccionar Modulos Fotovoltaicos

La idea principal es seleccionar el conjunto de modulos que generen mayor energia colectiva, para esto se debe evaluar la configuracion fisica sea en configuracion longitudinal (Portrait) o transversal (Landscape).
-->

# Introducción

La presente memoria tiene por finalidad identificar la combinación de módulo fotovoltaico y configuración de montaje que permita maximizar la potencia fotovoltaica instalada sobre la superficie disponible para el proyecto.

La geometría disponible determina la configuración de montaje y la potencia instalable. La elección del módulo se completa con la verificación de admisibilidad, eléctrica y mecánica.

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

## Requisitos de admisibilidad

| Requisito | Condición |
| :--- | :--- |
| Disponibilidad comercial | Verificable en @@MARKET@@ |
| Certificación @@CHECK_NAME_IEC61215@@ | Requerida |
| Certificación @@CHECK_NAME_IEC61730@@ | Requerida |
| Tensión máxima de sistema | Compatible con @@SYSTEM_VOLTAGE@@ V CC |
| Ficha técnica oficial | Disponible |
| Información dimensional | Disponible |

Un candidato es elegible cuando su disponibilidad comercial está verificada, cuenta con los datos eléctricos completos, admite la tensión de sistema requerida, tiene al menos una configuración geométrica admisible y no registra incumplimientos. Las certificaciones y fichas pendientes deberán obtenerse antes de la compra.

## Módulos candidatos

| ID | Fabricante | Modelo | Tecnología | Potencia [Wp] | Longitud [mm] | Ancho [mm] | Espesor [mm] | Peso [kg] | Eficiencia [%] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|---------------:|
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
| $P_p$, $P_l$ | Potencia instalada en Portrait y Landscape | kWp |
| $P_{max}$ | Potencia máxima instalable | kWp |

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

La potencia instalada es:

$$
P = \frac{N \cdot P_{STC}}{1000}
$$

## Configuración óptima

La configuración óptima de cada módulo es la que produce la mayor potencia instalada:

$$
P_{max} = \max \left( P_p,\; P_l \right)
$$

## Verificación eléctrica

Temperatura de celda máxima:

$$ T_{c,max} = T_{amb,max} + \frac{NMOT - T_{NMOT}}{G_{NMOT}} \cdot G + \Delta T_{mont} $$

Tensión de circuito abierto a temperatura mínima:

$$ V_{oc,frío} = V_{oc} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{mín} - T_{STC})\right] \cdot \left(1 + \frac{m_G}{100}\right) $$

Tensión de máxima potencia a temperatura de celda máxima, usando como aproximación el coeficiente de $V_{oc}$:

$$ V_{mp,caliente} = V_{mp} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{c,max} - T_{STC})\right] $$

Se adoptan $T_{amb,max} = @@AMBIENT_MAX@@$ °C, $T_{mín} = @@AMBIENT_MIN@@$ °C, $G = @@IRRADIANCE@@$ W/m², una corriente de diseño $I_{sc} \cdot @@CURRENT_FACTOR@@$, una temperatura de celda de referencia de @@STC_CELL@@ °C, condiciones NMOT de @@NMOT_AMBIENT@@ °C y @@NMOT_IRRADIANCE@@ W/m², un margen de @@VOC_MARGIN@@ % sobre $V_{oc}$ por irradiancia y un sobrecalentamiento por el montaje de @@MOUNTING_RISE@@ °C.

## Verificación mecánica de catálogo

La carga de diseño equivalente que soporta el módulo resulta de dividir la carga de ensayo por @@SAFETY_FACTOR@@ (IEC 61215). @@LOAD_BASIS@@

@@LOAD_WARNING@@

## Criterio de selección

Entre los candidatos elegibles se selecciona el de mayor potencia máxima instalable y, a igual potencia, el de menor peso por módulo.

# Resultados

## Evaluación geométrica

@@HEAD_INDIVIDUAL@@
@@ROWS_INDIVIDUAL@@

| ID | Configuración | Filas | Ancho proyectado [m] | Vuelo por lado [m] | Longitud ocupada [m] | Admisible |
|------|------|------:|------:|------:|------:|------|
@@ROWS_GEOMETRY@@

## Admisibilidad

| ID | Disponibilidad | IEC 61215 | IEC 61730 | Ficha técnica | Tensión máx. [V] | Datos eléctricos | Elegible |
|------|------|------|------|------|------:|------|------|
@@ROWS_ADMISSIBILITY@@

## Verificación eléctrica de los candidatos

| ID | Voc STC [V] | Vmp STC [V] | Isc [A] | T celda máx. [°C] | Voc a Tmín [V] | Vmp a Tcelda máx. [V] | Isc de diseño [A] | Máx. módulos/string a @@SYSTEM_VOLTAGE@@ V | Máx. módulos/string a @@ALT_VOLTAGE@@ V |
|------|------:|------:|------:|------:|------:|------:|------:|------:|------:|
@@ROWS_ELECTRICAL@@

## Verificación mecánica de los candidatos

| ID | Peso [kg] | Peso por unidad de superficie [kPa] | Carga de ensayo informada [Pa] | Capacidad de diseño frontal [Pa] | Capacidad de diseño posterior [Pa] |
|------|------:|------:|------|------:|------:|
@@ROWS_MECHANICAL@@

## Seguridad, degradación y garantía de los candidatos

| ID | Clase IEC 61730 | Diodos de bypass | Degradación primer año [%] | Degradación anual [%] | Garantía de producto [años] | Garantía de potencia [años] |
|------|------|------:|------:|------:|------:|------:|
@@ROWS_SAFETY@@

## Ranking de alternativas

| Ranking | ID | Configuración óptima | Cantidad de módulos | Potencia máxima instalable [kWp] | Peso por módulo [kg] | Elegible |
|---------:|------|------|------:|------:|------:|------|
@@ROWS_RANKING@@

# Conclusiones

## Justificación de la selección

La alternativa adoptada presenta la mayor potencia fotovoltaica instalable entre los candidatos elegibles, @@SELECTED_KWP@@ kWp en configuración @@SELECTED_CONFIGURATION@@.

Cantidad de alternativas elegibles que alcanzan esa misma potencia: @@TIE_COUNT@@. Entre ellas, el criterio de menor peso por módulo selecciona @@SELECTED_ID@@ con @@SELECTED_WEIGHT@@ kg.

## Parámetros adoptados

Los siguientes valores son los datos de entrada de las memorias posteriores.

| Parámetro | Valor |
|-----------|--------|
| ID | @@SELECTED_ID@@ |
| Fabricante | @@SELECTED_BRAND@@ |
| Modelo | @@SELECTED_MODEL@@ |
| Tecnología celular | @@SELECTED_TECHNOLOGY@@ |
| Potencia nominal [Wp] | @@SELECTED_POWER@@ |
| Longitud [mm] | @@SELECTED_LENGTH@@ |
| Ancho [mm] | @@SELECTED_WIDTH@@ |
| Espesor [mm] | @@SELECTED_THICKNESS@@ |
| Peso [kg] | @@SELECTED_WEIGHT@@ |
| Eficiencia [%] | @@SELECTED_EFFICIENCY@@ |
| Configuración adoptada | @@SELECTED_CONFIGURATION@@ |
| Cantidad máxima de módulos | @@SELECTED_COUNT@@ |
| Potencia fotovoltaica instalada [kWp] | @@SELECTED_KWP@@ |
| Aprovechamiento de la longitud disponible [%] | @@SELECTED_USE_PCT@@ |
| Vuelo lateral por lado [m] | @@SELECTED_OVERHANG@@ |
| Longitud libre en cada extremo [m] | @@SELECTED_END_CLEARANCE@@ |
| Módulos retirados por estructura, dilatación y acceso | @@REMOVED_MODULES@@ |
| Tramos de riel | @@SELECTED_SEGMENTS@@ |
| Cortes de dilatación | @@SELECTED_BREAKS@@ |
| Pasos de mantenimiento | @@SELECTED_WALKWAYS@@ |

El aprovechamiento es la relación entre la longitud ocupada por la fila de módulos y la longitud disponible.

# Referencias

@@LIST_STANDARDS@@
- Fichas técnicas oficiales de los fabricantes evaluados.
- Documentación técnica y comercial utilizada durante el relevamiento de alternativas.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Longitud útil disponible | @@AVAILABLE_LENGTH@@ m |
| Ancho útil disponible | @@AVAILABLE_WIDTH@@ m |
| Inclinación del plano | @@TILT@@° |
| Tensión de sistema | @@SYSTEM_VOLTAGE@@ V CC |
| Temperaturas ambiente de diseño | @@AMBIENT_MIN@@ °C a @@AMBIENT_MAX@@ °C |
| Irradiancia de diseño | @@IRRADIANCE@@ W/m² |

## Anexo B - Evidencia gráfica

![Configuraciones de montaje](./assets/mounting_configurations.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Sección transversal de las configuraciones de montaje del módulo seleccionado sobre el ancho disponible.
:::

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $F$ | Cantidad de filas transversales | - |
| $v$ | Vuelo lateral por lado | m |
| $L_{oc}$ | Longitud ocupada por la fila | m |
| $N$ | Cantidad de módulos | - |
| $P_{max}$ | Potencia máxima instalable | kWp |

## Anexo D - Fuentes de los módulos evaluados

@@LIST_SOURCES@@

Antes de la compra deberán incorporarse, para cada alternativa, la ficha técnica oficial y el plano dimensional emitidos por el fabricante.
