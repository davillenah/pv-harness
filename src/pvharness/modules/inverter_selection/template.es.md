<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

@@CLAUSE_PURPOSE@@

El inversor es el elemento que convierte la energía de corriente continua de los módulos en corriente alterna utilizable por el tablero de la carga. Su potencia, su rango de tensiones de entrada y su capacidad de integrar almacenamiento condicionan el diseño del resto del sistema, de modo que su selección se realiza una vez conocidas las características del generador.

@@CLAUSE_NEEDS@@

@@CLAUSE_RESULT@@

# Datos de diseño

Los requerimientos del proyecto y las características de los equipos candidatos se resumen a continuación.

## Requerimientos del proyecto

| **Requerimiento** | **Valor** |
|---|---|
| Generador | @@N@@ módulos de @@MODULE_POWER@@ Wp = @@KWP@@ kWp (FV-MC-03-L) |
| Red de conexión | @@GRID@@ |
@@CLAUSE_REGIME@@
| Carga principal | @@LOAD@@ |
@@CLAUSE_SUPPLY@@
| Disponibilidad | Que se consiga en @@COUNTRY@@ |

## Inversores considerados

@@INVERTER_AVAILABILITY@@

@@TABLE_INVERTERS@@

@@INVERTER_COMMON@@

# Metodología general de cálculo

La selección del inversor no depende solo de su potencia nominal: debe verificarse que el generador respete los límites de entrada del equipo y que el recorte de potencia en las horas de máxima irradiancia sea despreciable.

## Objetivo de la metodología

La metodología compara configuraciones alternativas de inversores según la relación entre potencia continua y alterna, el máximo de entrada fotovoltaica y el recorte anual de energía, y adopta la que mejor responde a los requerimientos del proyecto.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la selección de los inversores](./assets/inverter_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la selección de los inversores.
:::

@@CLAUSE_SEQUENCE@@

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$ | Potencia del generador en STC | kWp |
| $P_{AC}$ | Potencia nominal de alterna | kW |
| $r$ | Relación DC/AC | - |
| $G_T$ | Irradiancia en el plano del generador | W/m² |
| $T_c$ | Temperatura de celda | °C |
| $k_{DC}$ | Factor de pérdidas de continua | - |
| $\eta$ | Rendimiento europeo del inversor | - |
| $\gamma$ | Coeficiente de temperatura de la potencia | %/°C |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Relación DC/AC | Dimensionamiento del inversor |
| Perfil horario del día medio | Estimación del recorte de potencia |
| IEC 62109 / IEC 62116 | Seguridad y protección anti-isla de inversores |
@@CLAUSE_METHOD@@

El perfil horario se obtiene con el modelo de transposición de la memoria FV-MC-01 y se complementa con un caso de irradiancia instantánea @@BOOST_PCT@@ % mayor, que representa el efecto de reflexión de nubes.

## Formulación de los cálculos

### Relación DC/AC

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

Se verifica además que $P_{DC,STC} \leq P_{DC,máx}$ del inversor, y que la tensión y la corriente de cada string cumplan los límites de entrada, lo que se verifica en el diseño de continua (FV-MC-07).

### Recorte de potencia

Se estima el perfil horario medio de cada mes con el modelo de FV-MC-01 (inclinación de @@TILT@@°, acimut de @@AZIMUTH@@°). La potencia continua en cada hora es

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

con $k_{DC} = @@K_DC@@$ (suciedad, desajuste, cables de continua y otras pérdidas, de acuerdo con el criterio de proyecto) y un rendimiento del inversor de @@EFFICIENCY@@ %. La potencia de alterna se limita a la potencia nominal del equipo y la de entrada a su máximo de continua. El perfil medio no contiene los picos por reflexión de nubes, por lo que se presenta también un caso con irradiancia instantánea @@BOOST_PCT@@ % mayor como sensibilidad sobre el perfil del día medio: no es una cota superior del recorte en los picos.

## Alcance de la metodología

@@CLAUSE_SCOPE@@

@@CLAUSE_SCOPE_STORAGE@@
- el diseño de continua y de alterna;
- la configuración de los strings;
- la evaluación económica.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Comparación de configuraciones

@@TABLE_CONFIGURATIONS@@

@@LIST_CONFIGURATIONS@@

![Comparación entre las configuraciones de inversores analizadas](./assets/configuration_comparison.png){ width=75% }

::: {custom-style="Anexo"}
Figura 2. Comparación entre las configuraciones de inversores analizadas.
:::

## Sensibilidad a la relación DC/AC

La tabla evalúa el modelo de inversor adoptado con la cantidad de unidades que acerca la relación DC/AC a cada valor objetivo, con los mismos perfiles horarios del día medio de cada mes, multiplicados por los días del mes, que el recorte de la comparación. Se marca la configuración adoptada. Una cantidad entera de inversores no alcanza todas las relaciones objetivo, por lo que los objetivos que llevan a la misma cantidad de unidades comparten una fila.

@@TABLE_SENSITIVITY@@

La pérdida anual por recorte proviene de perfiles del día medio, que no contienen los picos de irradiancia: subestima el recorte en los picos y no debe leerse como la pérdida en el pico.

## Configuración adoptada

@@ADOPTED_SENTENCE@@

| **Parámetro** | **Valor** |
|---|---|
| Strings por inversor (módulos en serie) | @@PLAN@@ |
| Relación DC/AC | @@RATIO@@ |
| Corriente nominal de alterna, total | @@IAC_NOM@@ A (máx. @@IAC_MAX@@ A) |
| Potencia máxima de entrada FV | @@UNIT_PDC_MAX@@ kW por inversor, utilizada al @@DC_USE_PCT@@ % |
| Potencia de continua en frío y despejado | @@COLD_DC@@ kW por inversor (a @@COLD_CELL@@ °C y @@PEAK_IRRADIANCE@@ W/m², sin pérdidas), @@COLD_RELATION@@ de @@UNIT_PDC_MAX@@ kW |

@@COLD_COMMENT@@

@@PEAK_CONDITION@@

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figura 3. Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores.
:::

@@PEAK_COMMENT@@

> **Nota.** Las curvas corresponden al día medio de cada mes según el modelo de la metodología; no representan los picos instantáneos por reflexión de nubes.

@@CLAUSE_FLOW_SECTION@@

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Inversores | @@ADOPTED_INVERTERS@@ |
| Potencia de alterna | @@AC_POWER@@ kW nominales (@@AC_POWER_MAX@@ kW máximos) |
| Relación DC/AC | @@RATIO@@ |
| Recorte anual de energía | @@CLIPPING@@ % (perfil medio); @@CLIPPING_BOOST@@ % (con irradiancia +@@BOOST_PCT@@ %)@@BOOST_CAVEAT@@ |
| Corriente nominal de alterna total | @@IAC_NOM@@ A |
@@CLAUSE_DATA_ROWS@@

## Especificación técnica mínima del inversor

| **Característica** | **Requisito** |
|---|---|
@@CLAUSE_SPEC_TYPE@@
| Potencia nominal total de alterna | @@SPEC_POWER@@ |
| Tensión de salida | @@GRID_SPEC@@ |
| Entradas de continua | @@SPEC_DC_INPUTS@@ |
| Rendimiento europeo | ≥ @@SPEC_EFFICIENCY@@ % |
@@CLAUSE_SPEC_FLOW@@
| Protecciones | Antiisla, polaridad inversa, aislación, corriente residual, sobretensión de continua tipo II |
| Normas | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC según IEC 61000-6 |
| Protección ambiental | IP65 o superior |
| Disponibilidad | Representante o servicio técnico en @@COUNTRY@@ |

# Conclusiones

@@CONCLUSION@@

@@CLAUSE_CONCLUSION@@

# Referencias

- IEC 62109-1 / 62109-2. *Safety of power converters for use in photovoltaic power systems*.
- IEC 62116. *Utility-interconnected photovoltaic inverters – Test procedure of islanding prevention measures*.
@@CLAUSE_GRID_STANDARD@@
- Hojas de datos de los inversores @@INVERTER_BRANDS@@ @@INVERTER_MODELS@@.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Generador | @@N@@ módulos de @@MODULE_POWER@@ Wp (@@KWP@@ kWp) |
| Red | @@GRID_SHORT@@ |
@@CLAUSE_ANNEX_REGIME@@
| Carga | @@LOAD_SHORT@@ |
@@CLAUSE_ANNEX_TYPE@@
| Configuración adoptada | @@UNITS_SHORT@@ (@@AC_POWER@@ kW) |
| Relación DC/AC | @@RATIO@@ |
@@CLAUSE_ANNEX_BATTERY@@

## Anexo B - Evidencia gráfica

### Comparación y operación

![Comparación entre las configuraciones de inversores analizadas](./assets/configuration_comparison.png)

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png)

@@CLAUSE_FIGURE@@

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la selección de los inversores](./assets/inverter_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$ | Potencia del generador en STC | kWp |
| $P_{AC}$ | Potencia nominal de alterna | kW |
| $r$ | Relación DC/AC | - |
| $G_T$ | Irradiancia en el plano | W/m² |
| $T_c$ | Temperatura de celda | °C |
| $k_{DC}$ | Factor de pérdidas de continua | - |
