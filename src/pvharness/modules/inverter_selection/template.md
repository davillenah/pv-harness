# Introducción

El presente estudio tiene por objeto definir el inversor del sistema fotovoltaico: comparar las configuraciones posibles con equipos disponibles en el mercado de @@COUNTRY@@, verificar su compatibilidad con el generador y establecer los criterios para el funcionamiento sin inyección a la red y para la incorporación futura de un banco de baterías.

El inversor es el elemento que convierte la energía de corriente continua de los módulos en corriente alterna utilizable por el tablero de la carga. Su potencia, su rango de tensiones de entrada y su capacidad de integrar almacenamiento condicionan el diseño del resto del sistema, de modo que su selección se realiza una vez conocidas las características del generador.

Dos requerimientos del proyecto orientan la selección: el sistema no debe inyectar energía a la red de la distribuidora y debe quedar preparado para incorporar baterías en el futuro. Ambos requerimientos favorecen a los inversores híbridos @@PHASE_PLURAL@@ de alta tensión, que permiten controlar el intercambio con la red y admiten la conexión de baterías sin reemplazar el equipo.

El resultado final del estudio es la selección del inversor, la relación entre potencia continua y alterna, la estimación del recorte de potencia y los criterios de inyección cero y de preparación para el almacenamiento.

# Datos de diseño

Los requerimientos del proyecto y las características de los equipos candidatos se resumen a continuación.

## Requerimientos del proyecto

| **Requerimiento** | **Valor** |
|---|---|
| Generador | @@N@@ módulos de @@MODULE_POWER@@ Wp = @@KWP@@ kWp (FV-MC-03) |
| Red de conexión | @@GRID@@ |
| Régimen | Autoconsumo, sin inyección a la red |
| Carga principal | @@LOAD@@ |
| Alimentación del tablero | Dos fuentes: generador fotovoltaico y distribuidora |
| Almacenamiento | No en esta etapa; sistema preparado para un banco de baterías futuro |
| Tipo de inversor | Híbrido (acepta baterías sin reemplazar el equipo) |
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

Cada etapa depende de las anteriores: los requerimientos definen los candidatos, éstos se comparan por su relación DC/AC y recorte, y la configuración adoptada determina la forma de implementar la inyección cero y la preparación para baterías.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$ | Potencia del generador en STC | kWp |
| $P_{AC}$ | Potencia nominal de alterna | kW |
| $r$ | Relación DC/AC | - |
| $G_T$ | Irradiancia en el plano del generador | kW/m² |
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
| Medición con transformadores de corriente | Control de inyección cero |

El perfil horario se obtiene con el modelo de transposición de la memoria FV-MC-01 y se complementa con un caso de irradiancia instantánea @@BOOST_PCT@@ % mayor, que representa el efecto de reflexión de nubes.

## Formulación de los cálculos

### Relación DC/AC

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

Se verifica además que $P_{DC,STC} \leq P_{DC,máx}$ del inversor, y que la tensión y la corriente de cada string cumplan los límites de entrada, lo que se verifica en el diseño de continua (FV-MC-07).

### Recorte de potencia

Se estima el perfil horario medio de cada mes con el modelo de FV-MC-01 (inclinación de @@TILT@@°, acimut de @@AZIMUTH@@°). La potencia continua en cada hora es

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

con $k_{DC} = @@K_DC@@$ (suciedad, desajuste, cables de continua y otras pérdidas, de acuerdo con el criterio de proyecto) y un rendimiento del inversor de @@EFFICIENCY@@ %. La potencia de alterna se limita a la potencia nominal del equipo y la de entrada a su máximo de continua. El perfil medio no contiene los picos por reflexión de nubes, por lo que se presenta también un caso con irradiancia instantánea @@BOOST_PCT@@ % mayor como cota superior del recorte.

## Alcance de la metodología

La presente memoria determina el tipo y la cantidad de inversores y define las condiciones de operación sin inyección y de preparación para baterías.

- el dimensionamiento del banco de baterías;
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

## Configuración adoptada

@@ADOPTED_SENTENCE@@

| **Parámetro** | **Valor** |
|---|---|
| Strings por inversor (módulos en serie) | @@PLAN@@ |
| Relación DC/AC | @@RATIO@@ |
| Corriente nominal de alterna, total | @@IAC_NOM@@ A (máx. @@IAC_MAX@@ A) |
| Potencia máxima de entrada FV | @@UNIT_PDC_MAX@@ kW por inversor, utilizado al @@DC_USE_PCT@@ % |
| Potencia de continua en frío y despejado | @@COLD_DC@@ kW por inversor (a @@COLD_CELL@@ °C y @@PEAK_IRRADIANCE@@ W/m², sin pérdidas), @@COLD_RELATION@@ de @@UNIT_PDC_MAX@@ kW |

@@COLD_COMMENT@@

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figura 3. Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores.
:::

@@PEAK_COMMENT@@

> **Nota.** Las curvas corresponden al día medio de cada mes según el modelo de la metodología; no representan los picos instantáneos por reflexión de nubes.

## Funcionamiento sin inyección

El generador no debe inyectar energía a la red de la distribuidora. El esquema es el siguiente:

1. Se instala un medidor @@PHASE_ADJ@@ con transformadores de corriente (CT) en la acometida de la distribuidora, aguas arriba del punto de conexión de los inversores, que mide la potencia neta intercambiada con la red.
2. Los inversores, configurados en modo de inyección cero, reducen su producción cuando la potencia importada tiende a cero, de modo que la potencia generada nunca supere la demanda instantánea del tablero.
3. @@LOAD_BALANCE@@
4. Como protección de respaldo independiente del inversor se recomienda un relé de potencia inversa (función 32) que desconecte los inversores si se detecta flujo hacia la red.
5. Los CT deben ser de clase de precisión adecuada y estar dimensionados para la corriente de la acometida del tablero; la relación y el sentido se verifican en la puesta en servicio.

El fabricante debe confirmar por escrito el modo de limitación de exportación, el tiempo de respuesta y la precisión de la medición para el equipo suministrado. Además, es necesario consultar a la distribuidora los requisitos aplicables a una instalación sin inyección conectada a su red.

## Preparación para el banco de baterías

Los inversores seleccionados admiten baterías de alta tensión (@@BATTERY_RANGE@@ V) en @@BATTERY_INPUTS@@ entradas por unidad, con @@BATTERY_CURRENTS@@ A de carga y descarga. Para que la incorporación futura no requiera reemplazar equipos ni modificar la instalación se prevé:

- espacio físico para el gabinete o rack de baterías junto a los inversores, con ventilación y acceso;
- conductos y bandejas de continua para el cableado de baterías, y reserva de alimentación de comunicaciones (CAN/RS485) hacia los inversores;
- reserva de potencia y de espacio en el tablero de alterna para las protecciones asociadas;
- en el equipo suministrado, firmware y entradas de batería habilitados, y compatibilidad confirmada con la marca de batería que se elija (el fabricante publica una lista de baterías homologadas);
- el dimensionamiento del banco de baterías (capacidad y potencia) quedará a cargo de una memoria específica, cuando se conozca el perfil de uso de la carga.

@@BATTERY_LIMIT@@

![Esquema funcional del inversor híbrido con el generador, la red y la entrada de baterías prevista](./assets/hybrid_scheme.png){ width=85% }

::: {custom-style="Anexo"}
Figura 4. Esquema funcional del inversor híbrido con el generador, la red y la entrada de baterías prevista.
:::

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Inversores | @@ADOPTED_INVERTERS@@ |
| Potencia de alterna | @@AC_POWER@@ kW nominales (@@AC_POWER_MAX@@ kW máximos) |
| Relación DC/AC | @@RATIO@@ |
| Recorte anual de energía | @@CLIPPING@@ % (perfil medio); @@CLIPPING_BOOST@@ % (con irradiancia +@@BOOST_PCT@@ %) |
| Corriente nominal de alterna total | @@IAC_NOM@@ A |
| Inyección a la red | Cero (medidor con CT y relé de potencia inversa) |
| Almacenamiento | Preparado para un banco de batería de alta tensión |

## Especificación técnica mínima del inversor

| **Característica** | **Requisito** |
|---|---|
| Tipo | Híbrido @@PHASE_TYPE@@, con entrada para batería de alta tensión |
| Potencia nominal total de alterna | @@SPEC_POWER@@ |
| Tensión de salida | @@GRID_SPEC@@ |
| Entradas de continua | @@SPEC_DC_INPUTS@@ |
| Rendimiento europeo | ≥ @@SPEC_EFFICIENCY@@ % |
| Inyección cero | Función de limitación de exportación con CT, con respuesta ≤ @@SPEC_EXPORT_RESPONSE@@ s |
| Almacenamiento | Entradas de batería de @@SPEC_BATTERY_RANGE@@ V, con comunicación CAN/RS485 |
| Protecciones | Antiisla, polaridad inversa, aislación, corriente residual, sobretensión de continua tipo II |
| Normas | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC según IEC 61000-6 |
| Protección ambiental | IP65 o superior |
| Disponibilidad | Representante o servicio técnico en @@COUNTRY@@ |

# Conclusiones

@@CONCLUSION@@

El funcionamiento sin inyección se resuelve con un medidor con CT en la acometida y un relé de potencia inversa de respaldo. El sistema queda preparado para incorporar baterías de alta tensión sin reemplazo de equipos.

Pendientes: confirmar con el fabricante el modo de inyección cero y la homologación del equipo en @@COUNTRY@@; consultar a la distribuidora los requisitos para instalaciones sin inyección; y definir el perfil de uso de la carga para dimensionar el banco de baterías.

# Referencias

- IEC 62109-1 / 62109-2. *Safety of power converters for use in photovoltaic power systems*.
- IEC 62116. *Utility-interconnected photovoltaic inverters – Test procedure of islanding prevention measures*.
- AEA 90364-7-712. *Instalaciones eléctricas en inmuebles – Sistemas de alimentación solar fotovoltaica*.
- Hojas de datos de los inversores @@INVERTER_BRANDS@@ @@INVERTER_MODELS@@.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Generador | @@N@@ módulos de @@MODULE_POWER@@ Wp (@@KWP@@ kWp) |
| Red | @@GRID_SHORT@@ |
| Régimen | Autoconsumo sin inyección |
| Carga | @@LOAD_SHORT@@ |
| Tipo de inversor | Híbrido @@PHASE_TYPE@@ de alta tensión |
| Configuración adoptada | @@UNITS_SHORT@@ (@@AC_POWER@@ kW) |
| Relación DC/AC | @@RATIO@@ |
| Entradas de batería | @@BATTERY_INPUTS@@ por inversor, @@SPEC_BATTERY_RANGE@@ V |

## Anexo B - Evidencia gráfica

### Comparación y operación

![Comparación entre las configuraciones de inversores analizadas](./assets/configuration_comparison.png)

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png)

### Esquema funcional

![Esquema funcional del inversor híbrido con el generador, la red y la entrada de baterías prevista](./assets/hybrid_scheme.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la selección de los inversores](./assets/inverter_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$ | Potencia del generador en STC | kWp |
| $P_{AC}$ | Potencia nominal de alterna | kW |
| $r$ | Relación DC/AC | - |
| $G_T$ | Irradiancia en el plano | kW/m² |
| $T_c$ | Temperatura de celda | °C |
| $k_{DC}$ | Factor de pérdidas de continua | - |
