<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto definir la configuración eléctrica del generador fotovoltaico en corriente continua: la agrupación de los módulos en strings, su conexión a las entradas de los inversores y la selección de los conductores y protecciones del lado de continua.

La energía que producen los módulos solo puede entregarse al inversor si la tensión y la corriente de cada string permanecen dentro de los límites del equipo en todas las condiciones de operación. Estas condiciones varían con la temperatura: en una mañana fría y despejada la tensión de los módulos es máxima, y en una tarde calurosa con las celdas calientes es mínima. La longitud de cada string debe verificarse en ambos extremos.

Además de los límites de tensión, el diseño debe asegurar que los conductores soporten la corriente de diseño con una caída de tensión reducida, y que las protecciones eviten situaciones de riesgo ante fallas, sobretensiones o trabajos de mantenimiento.

El resultado final del estudio es la configuración de los strings, la sección de los conductores y las protecciones de continua, que constituyen los datos de entrada para el diseño de alterna y para el montaje sobre la estructura.

# Datos de diseño

El diseño de continua parte de las características eléctricas del módulo adoptado en la memoria FV-MC-03 y de los límites de entrada del inversor seleccionado en la memoria FV-MC-06. Ambos conjuntos de datos se resumen a continuación.

## Módulo

| **Parámetro** | **Valor** |
|---|---|
| Modelo | @@MODULE_NAME@@ |
| Pmáx / Vmp / Imp (STC) | @@PMAX@@ Wp / @@VMP@@ V / @@IMP@@ A |
| Voc / Isc (STC) | @@VOC@@ V / @@ISC@@ A |
| Coeficientes de temperatura Pmáx / Voc | @@G_PMAX@@ / @@G_VOC@@ %/°C |
| Fusible máximo en serie | @@FUSE@@ A |
| Tensión máxima del sistema | @@SYSTEM_V@@ V CC |
| Temperatura ambiente de diseño, máx. / mín. | @@T_MAX@@ / @@T_MIN@@ °C |

Valores derivados (FV-MC-03): $V_{oc}$ a @@T_MIN@@ °C = @@VOC_COLD@@ V; $V_{mp}$ a @@T_MIN@@ °C = @@VMP_COLD@@ V; $V_{mp}$ con celda a @@T_CELL@@ °C = @@VMP_HOT@@ V.

## Inversor

@@INVERTER_SENTENCE@@

| **Parámetro** | **Valor** |
|---|---|
| Tensión máxima de entrada | @@VDC_MAX@@ V |
| Rango MPPT | @@MPPT_LOW@@–@@MPPT_HIGH@@ V |
| Rango de tensión a plena carga | @@VFULL@@–@@MPPT_HIGH@@ V |
| MPPT / strings por MPPT | @@MPPT_COUNT@@ / @@STRINGS_PER_MPPT@@ |
| Corriente máxima por MPPT / Isc máxima | @@INV_I_MPPT@@ A / @@INV_ISC_MPPT@@ A |
| Potencia máxima de entrada FV | @@INV_PDC_MAX@@ kW |

# Metodología general de cálculo

La configuración de un generador fotovoltaico no se obtiene a partir de la potencia total, sino de la compatibilidad entre cada string y la entrada del inversor al que se conecta.

## Objetivo de la metodología

La metodología adoptada determina el número de módulos por string que respeta los límites de tensión y de corriente del inversor, y dimensiona los conductores y protecciones que corresponden a esa configuración.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo del diseño eléctrico de corriente continua](./assets/dc_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo del diseño eléctrico de corriente continua.
:::

Cada etapa utiliza los resultados de la anterior: el número de módulos por string define la tensión y la corriente por entrada, y éstas determinan la sección de los conductores y las protecciones.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $n$ | Módulos por string | - |
| $V_{oc}$ | Tensión de circuito abierto | V |
| $V_{mp}$ | Tensión de máxima potencia | V |
| $I_{sc}$ | Corriente de cortocircuito | A |
| $I_{mp}$ | Corriente de máxima potencia | A |
| $\gamma_{V_{oc}}$ | Coeficiente de temperatura de la tensión | %/°C |
| $T_{min}$, $T_{c}$ | Temperatura mínima ambiente y de celda caliente | °C |
| $\rho$ | Resistividad del cobre a @@CONDUCTOR_TEMP@@ °C | Ω·mm²/m |
| $L$ | Longitud del circuito (ida y vuelta) | m |
| $S$ | Sección del conductor | mm² |
| $\Delta V$ | Caída de tensión | V, % |
| $I_z$ | Capacidad de corriente del conductor | A |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Corrección de tensión por temperatura | Tensión del módulo en frío y en calor |
| IEC 62548 | Diseño de generadores fotovoltaicos |
| EN 50618 | Cables solares de 1,5 kV en continua |
| IEC 60364-5-52 | Capacidad de corriente de los conductores |
@@CLAUSE_STANDARD_ROW@@

Los criterios anteriores constituyen la práctica habitual en ingeniería fotovoltaica y se aplican de forma conservadora, adoptando las condiciones de temperatura más desfavorables para cada verificación.

## Formulación de los cálculos

### Longitud del string

Máximo por tensión (condición de frío):

$$ n_{máx} \leq \frac{V_{dc,máx}}{V_{oc,frío}} \qquad\text{y}\qquad n_{máx} \leq \frac{V_{MPPT,máx}}{V_{mp,frío}} $$

Mínimo por el rango de operación (condición de calor):

$$ n_{mín} \geq \frac{V_{MPPT,plena\ carga,mín}}{V_{mp,caliente}} $$

### Caída de tensión

$$ \Delta V = \frac{I_{mp} \cdot \rho \cdot L}{S} \qquad \Delta V\,[\%] = \frac{\Delta V}{n \cdot V_{mp}} \cdot 100 $$

siendo $L$ la longitud total del circuito (ida y vuelta), $\rho = @@RHO@@\;\Omega\cdot mm^2/m$ a @@CONDUCTOR_TEMP@@ °C y $S$ la sección.

### Corriente de diseño de los conductores

$$ I_{diseño} = @@CURRENT_FACTOR@@ \cdot I_{sc} = @@ISC_DESIGN@@\;A \qquad I_{z} = I_{z,30°C} \cdot k_T $$

## Alcance de la metodología

La presente memoria define la configuración de continua del generador, desde los módulos hasta las entradas de los inversores.

- diseño del lado de alterna;
- selección de inversores;
- verificación estructural de la fijación del cableado;
@@CLAUSE_EXCLUDED_STORAGE@@

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Longitud de los strings

| **Verificación** | **Resultado** |
|---|---|
| Máximo por tensión de entrada (@@VDC_MAX@@ V / @@VOC_COLD@@ V) | @@N_MAX_VOLTAGE@@ módulos |
| Máximo por rango MPPT (@@MPPT_HIGH@@ V / @@VMP_COLD@@ V) | @@N_MAX_MPPT@@ módulos |
| Mínimo para plena carga (@@VFULL@@ V / @@VMP_HOT@@ V) | @@N_MIN_FULL@@ módulos |
| Mínimo para el rango MPPT (@@MPPT_LOW@@ V / @@VMP_HOT@@ V) | @@N_MIN_MPPT@@ módulos |

El rango admisible es de @@N_MIN_FULL@@ a @@N_MAX@@ módulos por string. Se adoptan strings de **@@LENGTHS@@ módulos**; los @@N@@ módulos se reparten así: @@PLAN@@. @@PARALLEL_SENTENCE@@

![Tensión del string frente a la ventana de operación del inversor](./assets/voltage_window.png){ width=80% }

::: {custom-style="Anexo"}
Figura 2. Tensión del string frente a la ventana de operación del inversor.
:::

@@WINDOW_COMMENT@@

> **Nota.** El rango admisible de módulos por string es de @@N_MIN_FULL@@ a @@N_MAX@@.

## Configuración adoptada

Los módulos se numeran del 1 al @@N@@ a lo largo de los @@STRUCTURE_LENGTH@@ m de la estructura, con un paso de @@PITCH@@ m. @@INVERTER_PLACEMENT@@

@@TABLE_STRINGS@@

@@STRING_CHECK@@

![Agrupación de los @@N@@ módulos en @@STRING_COUNT@@ strings conectados a los inversores](./assets/string_topology.png){ width=100% }

::: {custom-style="Anexo"}
Figura 3. Agrupación de los @@N@@ módulos en @@STRING_COUNT@@ strings conectados a los inversores.
:::

Los strings se numeran a lo largo de la estructura y se conducen hacia los inversores, a @@INVERTER_HEIGHT@@ m sobre el nivel de piso. Los strings de los extremos son los de mayor longitud de cable.

## Corrientes por MPPT

@@TABLE_MPPT@@

@@MPPT_COMMENT@@

## Sección de los conductores

Conductor solar de cobre estañado, doble aislación, con resistencia a la intemperie y a los rayos UV, para 1,5 kV CC (tipo H1Z2Z2-K según EN 50618).

@@TABLE_SECTIONS@@

@@SECTION_COMMENT@@

![Caída de tensión de cada string con cable de @@SECTION@@ mm²](./assets/string_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figura 4. Caída de tensión de cada string con cable de @@SECTION@@ mm².
:::

## Protecciones de continua

| **Elemento** | **Criterio** |
|---|---|
| Fusibles de string | @@FUSE_CRITERION@@ |
| Seccionador de continua | Uno por inversor, de @@VDC_MAX@@ V CC, que permita la apertura bajo carga de las entradas; integrado en el inversor o externo, con enclavamiento |
| Protección contra sobretensiones | Descargador tipo II en continua, @@VDC_MAX@@ V; integrado en el inversor, a verificar en su documentación |
| Conectores | Tipo MC4 compatible, de la misma marca y modelo en cada par, con la corriente y la tensión nominales del conductor |
| Equipotencialidad | Marcos de los módulos y rieles unidos entre sí y a la malla de puesta a tierra con conductor de cobre de al menos @@BONDING_SECTION@@ mm², con puentes en las juntas de dilatación |
| Identificación | Cada string con etiqueta de polaridad, número y tensión en ambos extremos |
| Tendido | Los conductores recorren los rieles bajo los módulos, sujetos con abrazaderas resistentes a UV; los positivos y negativos de un mismo string se tienden juntos para reducir la superficie de lazo inductivo |

## Ensayos previos a la puesta en servicio

Verificación de polaridad y de $V_{oc}$ de cada string, medición de la corriente de cortocircuito, medición de la resistencia de aislación (≥ 1 MΩ a @@VDC_MAX@@ V) y comprobación de la continuidad de la equipotencialidad.

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Módulos | @@N@@ × @@PMAX@@ Wp = @@KWP@@ kWp |
| Inversores | @@INVERTERS_SHORT@@ |
| Strings | @@STRING_COUNT@@ (@@PLAN@@) |
| MPPT utilizados | @@MPPT_USED@@ por inversor (de @@MPPT_COUNT@@) |
| Tensión máxima en frío (string de @@NMAX@@) | @@STRING_VOC_COLD@@ V |
| Conductor | Solar @@SECTION@@ mm² Cu, 1,5 kV CC |
| Caída de tensión máxima | @@WORST_DROP@@ % |
| Fusibles de string | @@FUSE_RESULT@@ |

# Conclusiones

@@CONCLUSION@@

La ubicación de los inversores y las longitudes de los strings se confirmarán cuando se defina la posición del tablero de la carga.

# Referencias

- IEC 62548. *Photovoltaic (PV) arrays – Design requirements*.
- EN 50618. *Electric cables for photovoltaic systems*.
@@CLAUSE_REFERENCE@@
- Hoja de datos del inversor @@INVERTER_NAME@@ y ficha del módulo @@MODULE_NAME@@.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Módulo | @@MODULE_NAME@@, @@PMAX@@ Wp |
| Voc / Vmp / Isc / Imp (STC) | @@VOC@@ V / @@VMP@@ V / @@ISC@@ A / @@IMP@@ A |
| Temperatura de diseño | @@T_MIN@@ °C / @@T_MAX@@ °C ambiente |
| Inversores | @@INVERTERS_SHORT@@ |
| Rango MPPT | @@MPPT_LOW@@ a @@MPPT_HIGH@@ V (plena carga desde @@VFULL@@ V) |
| Tensión máxima de entrada | @@VDC_MAX@@ V |
| Ubicación de los inversores | @@INVERTER_LOCATION@@, +@@INVERTER_HEIGHT@@ m NPT |
| Strings | @@STRING_COUNT@@ strings de @@LENGTHS@@ módulos |

## Anexo B - Evidencia gráfica

### Configuración de strings

![Agrupación de los @@N@@ módulos en @@STRING_COUNT@@ strings conectados a los inversores](./assets/string_topology.png)

### Verificaciones de tensión y caída

![Tensión del string frente a la ventana de operación del inversor](./assets/voltage_window.png)

![Caída de tensión de cada string con cable de @@SECTION@@ mm²](./assets/string_voltage_drop.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo del diseño eléctrico de corriente continua](./assets/dc_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $n$ | Módulos por string | - |
| $V_{oc}$ | Tensión de circuito abierto | V |
| $V_{mp}$ | Tensión de máxima potencia | V |
| $I_{sc}$ | Corriente de cortocircuito | A |
| $I_{mp}$ | Corriente de máxima potencia | A |
| $\rho$ | Resistividad del cobre | Ω·mm²/m |
| $L$ | Longitud del circuito | m |
| $S$ | Sección del conductor | mm² |
| $\Delta V$ | Caída de tensión | % |
| $I_z$ | Capacidad de corriente | A |
