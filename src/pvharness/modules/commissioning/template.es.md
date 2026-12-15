<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente protocolo establece los ensayos de puesta en marcha del sistema fotovoltaico según la norma IEC 62446-1, y los valores que debe mostrar cada string para aceptarlo. Sus valores esperados salen del diseño eléctrico (FV-MC-02) y de la hoja de datos del módulo; las columnas de medición quedan en blanco para completarlas en obra.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Módulo fotovoltaico | @@MODULE@@ |
| Tensión de circuito abierto en condiciones estándar, $V_{oc}$ | @@VOC@@ V |
| Corriente de cortocircuito en condiciones estándar, $I_{sc}$ | @@ISC@@ A |
| Coeficiente de temperatura de $V_{oc}$, $\gamma_{V}$ | @@G_VOC@@ %/°C |
| Coeficiente de temperatura de $I_{sc}$, $\gamma_{I}$ | @@G_ISC@@ %/°C |
| Inversores | @@INVERTERS@@ × @@INVERTER@@ |
| Strings | @@STRINGS@@ |
| Esquema de conexión a tierra | @@EARTHING@@ |
| Irradiancia de referencia del ensayo, $G_{ref}$ | @@G_REF@@ W/m² |
| Temperatura de celda de referencia, $T_{ref}$ | @@T_REF@@ °C |
| Fuente de las condiciones de referencia | @@REF_SOURCE@@ |
| Tolerancia de $V_{oc}$ / de $I_{sc}$ | ± @@TOL_VOC@@ % / ± @@TOL_ISC@@ % |
| Fuente de las tolerancias | @@TOL_SOURCE@@ |

# Metodología general de cálculo

Los ensayos siguen la secuencia de la IEC 62446-1 para la categoría 1, con el sistema desconectado de la red y los seccionadores de continua abiertos:

1. Inspección visual de módulos, estructura, cableado, protecciones, rotulado y señalización.
2. Continuidad de los conductores de protección y de equipotencialidad.
3. Polaridad de cada string antes de conectarlo al inversor.
4. Tensión de circuito abierto de cada string.
5. Corriente de cortocircuito, o corriente de operación, de cada string.
6. Ensayos funcionales de seccionadores, protecciones e inversores, incluida la desconexión ante falta de red.
7. Resistencia de aislación de los circuitos de continua.

Cada medición se compara con su valor esperado, calculado para las condiciones del ensayo. Donde:

- $n$: módulos en serie del string;
- $V_{oc}$, $I_{sc}$: valores del módulo en condiciones estándar;
- $\gamma_{V}$, $\gamma_{I}$: coeficientes de temperatura del módulo, en %/°C;
- $G$, $T_c$: irradiancia en el plano y temperatura de celda durante la medición.

$$
V_{oc,esp} = n \, V_{oc} \left[ 1 + \frac{\gamma_{V}}{100} (T_c - 25) \right]
$$

$$
I_{sc,esp} = I_{sc} \, \frac{G}{1000} \left[ 1 + \frac{\gamma_{I}}{100} (T_c - 25) \right]
$$

La variación de $V_{oc}$ con la irradiancia es pequeña y queda dentro de la tolerancia. Si en obra las condiciones difieren de las de referencia, los valores esperados se recalculan con las mismas expresiones.

# Desarrollo del cálculo

## Tensión del sistema y ensayo de aislación

La tensión del sistema se toma como @@VOLTAGE_BASIS@@: @@SYSTEM_VOLTAGE@@ V. La tabla de ensayo adoptada es la siguiente (fuente: @@INSULATION_SOURCE@@).

@@TABLE_INSULATION@@

@@INSULATION_APPLIED@@

# Resultados

## Valores esperados y registro por string

Valores calculados para $G_{ref}$ = @@G_REF@@ W/m² y $T_{ref}$ = @@T_REF@@ °C.

@@TABLE_STRINGS@@

## Registro del ensayo de aislación

@@TABLE_INSULATION_RECORD@@

# Conclusiones

El sistema se acepta cuando cada string muestra la polaridad correcta, su tensión y su corriente quedan dentro de la banda indicada y la resistencia de aislación supera el mínimo, además de aprobar la inspección y los ensayos funcionales. Un valor fuera de la banda se investiga antes de conectar el string. El protocolo completado y firmado forma parte de la documentación de entrega.

# Referencias

- IEC 62446-1: Sistemas fotovoltaicos. Requisitos para ensayos, documentación y mantenimiento. Parte 1: sistemas conectados a la red.
- Memoria de cálculo FV-MC-02 de este proyecto.

# Anexos

## Anexo A - Información de entrada

Los valores de referencia, tolerancias y la tabla de ensayo de aislación son datos de entrada del proyecto, con la fuente indicada en cada caso.
