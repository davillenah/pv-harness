<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->


# Introducción

El presente documento fija la potencia de alterna que debe entregar la planta en las condiciones de reporte de la prueba de capacidad, según el método de la norma ASTM E2848, y su criterio de aceptación. Define además las magnitudes que mide el sistema de monitoreo según la norma IEC 61724-1, con la cantidad de sensores que corresponde a la potencia instalada.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Potencia del generador, $P_{STC}$ | @@KWP@@ kWp |
| Potencia nominal de alterna de los inversores, $P_{ac,n}$ | @@AC_KW@@ kW |
| Coeficiente de temperatura de potencia, $\gamma$ | @@G_PMAX@@ %/°C |
| Temperatura nominal de operación del módulo, NMOT | @@NMOT@@ °C (@@NMOT_AMB@@ °C, @@NMOT_G@@ W/m²) |
| Pérdidas de continua, $L_{cc}$ | @@DC_LOSS@@ % |
| Rendimiento del inversor, $\eta$ | @@ETA@@ % |
| Pérdidas de alterna, $L_{ca}$ | @@AC_LOSS@@ % |
| Irradiancia de reporte, $E_{RC}$ | @@E_RC@@ W/m² |
| Temperatura ambiente de reporte, $T_{RC}$ | @@T_RC@@ °C |
| Fuente de las condiciones de reporte | @@RC_SOURCE@@ |
| Reducción adicional durante la prueba, $L_p$ | @@DERATE@@ % |
| Tolerancia de aceptación | @@TOLERANCE@@ % |
| Irradiancia mínima de los datos válidos | @@MIN_G@@ W/m² |
| Duración de la prueba | @@DAYS@@ días |
| Fuente del criterio de la prueba | @@ACC_SOURCE@@ |
| Clase del sistema de monitoreo | @@CLASS@@ (@@CLASS_SOURCE@@) |

# Metodología general de cálculo

La prueba registra durante el período indicado la potencia de alterna, la irradiancia en el plano, la temperatura ambiente y la velocidad del viento. Con los datos válidos se ajusta la regresión de la norma ASTM E2848 y se evalúa en las condiciones de reporte; esa potencia medida se compara con la esperada. Donde:

- $T_c$: temperatura de celda en las condiciones de reporte;
- $P_{cc}$: potencia de continua esperada;
- $P_{esp}$: potencia de alterna esperada;
- $P_{ac,med}$: potencia medida, evaluada con la regresión en las condiciones de reporte.

$$
T_c = T_{RC} + (NMOT - T_{NMOT}) \frac{E_{RC}}{E_{NMOT}}
$$

$$
P_{cc} = P_{STC} \, \frac{E_{RC}}{1000} \left[ 1 + \frac{\gamma}{100} (T_c - 25) \right] (1 - L_{cc}) (1 - L_p)
$$

$$
P_{esp} = \min \left( P_{ac,n},\; P_{cc} \, \eta \, (1 - L_{ca}) \right)
$$

La prueba se aprueba cuando $P_{ac,med} \ge P_{esp} \, (1 - tolerancia)$.

# Desarrollo del cálculo

| Magnitud | Valor |
|------------|---------|
| Temperatura de celda, $T_c$ | @@CELL@@ °C |
| Potencia de continua esperada, $P_{cc}$ | @@DC_KW@@ kW |
| Potencia de alterna esperada, $P_{esp}$ | @@EXPECTED@@ kW |

@@LIMITED@@

# Resultados

## Criterio de aceptación de la prueba de capacidad

La planta aprueba la prueba si la potencia medida en las condiciones de reporte alcanza al menos **@@ACCEPTANCE@@ kW**.

## Sensores del sistema de monitoreo

@@TABLE_SENSORS@@

# Conclusiones

La potencia esperada en las condiciones de reporte es @@EXPECTED@@ kW y la mínima aceptable @@ACCEPTANCE@@ kW. El sistema de monitoreo registra las magnitudes indicadas para verificar la prueba y seguir el desempeño durante la operación.

# Referencias

- ASTM E2848: Método de ensayo para reportar el desempeño de sistemas fotovoltaicos no concentradores.
- IEC 61724-1: Desempeño de sistemas fotovoltaicos. Parte 1: Monitoreo.
- Memorias de cálculo FV-MC-02 y FV-MC-03 de este proyecto.

# Anexos

## Anexo A - Información de entrada

Las condiciones de reporte, la tolerancia, los criterios de los datos válidos, la clase del monitoreo y la cantidad de sensores por MWp son datos de entrada del proyecto, con su fuente.
