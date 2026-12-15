<!--
Memoria FV-MC-02: cálculo eléctrico integral (CC + CA) y selección de equipamiento. Documento escrito con los
marcadores del diseño eléctrico integral, de la selección de módulos (MS_) y del ajuste físico de los módulos (MF_).
La plantilla no contiene datos del proyecto, solo marcadores.
-->

# Objeto y alcance

## Objeto

@@CLAUSE_ED_PURPOSE@@

La memoria establece los criterios de selección del equipamiento, la metodología de diseño y los resultados de la verificación eléctrica integral del sistema, y reúne en un único documento:

1. la evaluación técnico-comparativa de los módulos y de los inversores candidatos, con la justificación de la selección;
2. la configuración serie-paralelo de los módulos (strings) y su verificación térmica frente a los seguidores MPPT;
3. el dimensionamiento de los conductores y de las protecciones de corriente continua;
4. el acoplamiento del inversor (relación DC/AC) y el circuito de evacuación y sus protecciones de corriente alterna hasta el tablero de conexión;
5. la verificación de las corrientes de cortocircuito, del poder de corte y de la selectividad de las protecciones;
6. el dimensionamiento de las canalizaciones;
7. la puesta a tierra, la protección contra contactos indirectos y la protección contra el rayo;
8. la arquitectura de comunicaciones, la medición y el control de inyección a la red.

@@CLAUSE_INV_NEEDS@@

@@CLAUSE_AC_BOARD@@

@@CLAUSE_ED_RESULT@@

## Alcance

La memoria abarca el sistema eléctrico desde los módulos hasta el punto de conexión con el tablero existente. No comprende:

- la carga principal (@@AC_LOAD@@) ni el equipo de medición y la acometida de la distribuidora, salvo los transformadores de corriente de la acometida que miden el intercambio, que se dimensionan aquí;
@@CLAUSE_INV_SCOPE_STORAGE@@
- la verificación estructural de la fijación del cableado;
- la producción de energía y la evaluación económica.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Normativa y planos eléctricos asociados

| **Norma** | **Aplicación** |
|---|---|
@@CLAUSE_ED_STANDARDS@@

# Datos de entrada

Los datos de partida provienen del módulo adoptado (FV-MC-02), de su implantación sobre la estructura (FV-MC-01), de las condiciones de diseño del sitio y de los equipos candidatos.

## Bases de diseño y condiciones ambientales

| **Parámetro** | **Símbolo** | **Valor** | **Unidad** |
|---|---|---|---|
| Temperatura ambiente mínima de diseño | $T_{amb,mín}$ | @@DC_T_MIN@@ | °C |
| Temperatura ambiente máxima de diseño | $T_{amb,máx}$ | @@DC_T_MAX@@ | °C |
| Temperatura máxima de celda | $T_{c,máx}$ | @@DC_T_CELL@@ | °C |
| Temperatura de referencia (STC, 1000 W/m², AM 1,5) | $T_{STC}$ | 25 | °C |

## Requerimientos del proyecto

| **Requerimiento** | **Valor** |
|---|---|
| Generador | @@INV_N@@ módulos de @@INV_MODULE_POWER@@ Wp = @@INV_KWP@@ kWp |
| Red de conexión | @@INV_GRID@@ |
@@CLAUSE_INV_REGIME@@
| Carga principal | @@INV_LOAD@@ |
@@CLAUSE_INV_SUPPLY@@
| Esquema de conexión a tierra | @@PE_EARTHING@@ |
| Disponibilidad de equipos | Que se consigan en @@INV_COUNTRY@@ |

## Instalación de alterna y protección de las personas

| **Parámetro** | **Valor** |
|---|---|
| Sistema | @@AC_GRID@@ |
| Longitud del alimentador de cada inversor al tablero (máx.) | @@AC_L@@ m |
| Conductor | @@AC_CONDUCTOR@@ |
| Resistencia a @@AC_R_TEMP@@ °C | @@AC_RESISTANCE@@ Ω/km |
| Corriente diferencial nominal | @@PE_RCD_MA@@ mA |
| Tensión de contacto límite convencional | @@PE_TOUCH_V@@ V |

# Selección de equipamiento

## Evaluación y selección del equipamiento principal

### Módulos fotovoltaicos candidatos

@@MS_DATA@@

@@MF_DEVELOPMENT@@

@@MF_RESULTS@@

@@MS_DEVELOPMENT@@

@@MS_RESULTS@@

@@MS_CONCLUSIONS@@

### Inversores candidatos

@@INV_INVERTER_AVAILABILITY@@

@@INV_TABLE_INVERTERS@@

@@INV_INVERTER_COMMON@@

### Comparación de configuraciones

@@INV_TABLE_CONFIGURATIONS@@

@@INV_LIST_CONFIGURATIONS@@

![Comparación entre las configuraciones de inversores analizadas](./assets/configuration_comparison.png){ width=75% }

::: {custom-style="Anexo"}
Figura 4. Comparación entre las configuraciones de inversores analizadas.
:::

### Sensibilidad a la relación DC/AC

La tabla evalúa el modelo de inversor adoptado con la cantidad de unidades que acerca la relación DC/AC a cada valor objetivo, con los mismos perfiles horarios del día medio de cada mes que el recorte de la comparación. Se marca la configuración adoptada; los objetivos que llevan a la misma cantidad de unidades comparten una fila.

@@INV_TABLE_SENSITIVITY@@

La relación DC/AC máxima admitida es @@INV_MAX_DC_AC@@; origen: @@INV_MAX_DC_AC_SOURCE@@.

La pérdida anual por recorte proviene de perfiles del día medio, que no contienen los picos de irradiancia: subestima el recorte en los picos y no debe leerse como la pérdida en el pico.

### Justificación de la selección del inversor

@@INV_ADOPTED_SENTENCE@@

@@CLAUSE_INV_FLOW_SECTION@@

### Especificación técnica mínima del inversor

| **Característica** | **Requisito** |
|---|---|
@@CLAUSE_INV_SPEC_TYPE@@
| Potencia nominal total de alterna | @@INV_SPEC_POWER@@ |
| Tensión de salida | @@INV_GRID_SPEC@@ |
| Entradas de continua | @@INV_SPEC_DC_INPUTS@@ |
| Rendimiento europeo | ≥ @@INV_SPEC_EFFICIENCY@@ % |
@@CLAUSE_INV_SPEC_FLOW@@
| Protecciones | Antiisla, polaridad inversa, aislación, corriente residual, sobretensión de continua tipo II |
| Normas | IEC 62109-1/-2, IEC 62116, IEC 61727, EMC según IEC 61000-6 |
| Protección ambiental | IP65 o superior |
| Disponibilidad | Representante o servicio técnico en @@INV_COUNTRY@@ |

## Datos consolidados de los equipos seleccionados

### Módulo seleccionado: @@DC_MODULE_NAME@@

| **Parámetro** | **Símbolo** | **Valor** | **Unidad** |
|---|---|---|---|
| Potencia máxima nominal (STC) | $P_{mpp}$ | @@DC_PMAX@@ | Wp |
| Tensión de circuito abierto | $V_{oc}$ | @@DC_VOC@@ | V |
| Tensión en el punto de máxima potencia | $V_{mpp}$ | @@DC_VMP@@ | V |
| Corriente de cortocircuito | $I_{sc}$ | @@DC_ISC@@ | A |
| Corriente en el punto de máxima potencia | $I_{mpp}$ | @@DC_IMP@@ | A |
| Coeficiente de temperatura de $V_{oc}$ | $\gamma_{V_{oc}}$ | @@DC_G_VOC@@ | %/°C |
| Coeficiente de temperatura de $P_{mpp}$ | $\gamma$ | @@DC_G_PMAX@@ | %/°C |
| Fusible máximo en serie | - | @@DC_FUSE@@ | A |
| Tensión máxima del sistema | - | @@DC_SYSTEM_V@@ | V CC |

### Inversor seleccionado

@@DC_INVERTER_SENTENCE@@

| **Parámetro** | **Símbolo** | **Valor** | **Unidad** |
|---|---|---|---|
| Tensión máxima de entrada | $V_{dc,máx}$ | @@DC_VDC_MAX@@ | V |
| Rango MPPT | $V_{MPPT}$ | @@DC_MPPT_LOW@@–@@DC_MPPT_HIGH@@ | V |
| Rango de tensión a plena carga | $V_{MPPT,plena\ carga}$ | @@DC_VFULL@@–@@DC_MPPT_HIGH@@ | V |
| MPPT / strings por MPPT | $N_{MPPT}$ | @@DC_MPPT_COUNT@@ / @@DC_STRINGS_PER_MPPT@@ | u |
| Corriente máxima por MPPT / Isc máxima | $I_{MPPT,máx}$ / $I_{sc,MPPT}$ | @@DC_INV_I_MPPT@@ / @@DC_INV_ISC_MPPT@@ | A |
| Potencia máxima de entrada FV | $P_{DC,máx}$ | @@DC_INV_PDC_MAX@@ | kW |
| Potencia nominal de alterna | $P_{AC}$ | @@AC_POWER@@ | kW |
| Sistema de alterna | - | @@AC_GRID@@ | - |
| Corriente nominal / máxima de salida | $I_{AC,nom}$ / $I_{AC,máx}$ | @@AC_I_NOM@@ / @@AC_I_MAX@@ | A |

# Ingeniería de corriente continua

## Corrección de tensiones del módulo por temperatura

Valores corregidos por temperatura: $V_{oc}$ a @@DC_T_MIN@@ °C = @@DC_VOC_COLD@@ V; $V_{mp}$ a @@DC_T_MIN@@ °C = @@DC_VMP_COLD@@ V; $V_{mp}$ con celda a @@DC_T_CELL@@ °C = @@DC_VMP_HOT@@ V.

## Acotación del número de módulos en serie

| **Verificación** | **Resultado** |
|---|---|
| Máximo por tensión de entrada (@@DC_VDC_MAX@@ V / @@DC_VOC_COLD@@ V) | @@DC_N_MAX_VOLTAGE@@ módulos |
| Máximo por rango MPPT (@@DC_MPPT_HIGH@@ V / @@DC_VMP_COLD@@ V) | @@DC_N_MAX_MPPT@@ módulos |
| Mínimo para plena carga (@@DC_VFULL@@ V / @@DC_VMP_HOT@@ V) | @@DC_N_MIN_FULL@@ módulos |
| Mínimo para el rango MPPT (@@DC_MPPT_LOW@@ V / @@DC_VMP_HOT@@ V) | @@DC_N_MIN_MPPT@@ módulos |

El rango admisible es de @@DC_N_MIN_FULL@@ a @@DC_N_MAX@@ módulos por string. Se adoptan strings de **@@DC_LENGTHS@@ módulos**; los @@DC_N@@ módulos se reparten así: @@DC_PLAN@@. @@DC_PARALLEL_SENTENCE@@

![Tensión del string frente a la ventana de operación del inversor](./assets/voltage_window.png){ width=80% }

::: {custom-style="Anexo"}
Figura 5. Tensión del string frente a la ventana de operación del inversor.
:::

@@DC_WINDOW_COMMENT@@

## Verificación eléctrica de los strings

Los módulos se numeran del 1 al @@DC_N@@ a lo largo de los @@DC_STRUCTURE_LENGTH@@ m de la estructura, con un paso de @@DC_PITCH@@ m. @@DC_INVERTER_PLACEMENT@@

@@DC_TABLE_STRINGS@@

@@DC_STRING_CHECK@@

![Agrupación de los @@DC_N@@ módulos en @@DC_STRING_COUNT@@ strings conectados a los inversores](./assets/string_topology.png){ width=100% }

::: {custom-style="Anexo"}
Figura 6. Agrupación de los @@DC_N@@ módulos en @@DC_STRING_COUNT@@ strings conectados a los inversores.
:::

Los strings se numeran a lo largo de la estructura y se conducen hacia los inversores, a @@DC_INVERTER_HEIGHT@@ m sobre el nivel de piso. Los strings de los extremos son los de mayor longitud de cable.

@@DC_WIRING@@

## Corrientes por MPPT

@@DC_TABLE_MPPT@@

@@DC_MPPT_COMMENT@@

## Dimensionamiento de cables de continua

Conductor solar de cobre estañado, doble aislación, con resistencia a la intemperie y a los rayos UV, para 1,5 kV CC (tipo H1Z2Z2-K según EN 50618).

@@DC_TABLE_SECTIONS@@

El límite de caída de tensión en continua es de @@DC_DV_MAX@@ %; origen: @@DC_DROP_SOURCE@@.

@@DC_SECTION_COMMENT@@

![Caída de tensión de cada string con cable de @@DC_SECTION@@ mm²](./assets/string_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figura 7. Caída de tensión de cada string con cable de @@DC_SECTION@@ mm².
:::

## Protecciones de continua

| **Elemento** | **Criterio** |
|---|---|
| Fusibles de string | @@DC_FUSE_CRITERION@@ |
| Seccionador de continua | Uno por inversor, de @@DC_VDC_MAX@@ V CC, que permita la apertura bajo carga de las entradas; integrado en el inversor o externo, con enclavamiento |
| Protección contra sobretensiones | Descargador tipo II en continua, @@DC_VDC_MAX@@ V; integrado en el inversor, a verificar en su documentación |
| Conectores | Tipo MC4 compatible, de la misma marca y modelo en cada par, con la corriente y la tensión nominales del conductor |
| Identificación | Cada string con etiqueta de polaridad, número y tensión en ambos extremos |

# Ingeniería de corriente alterna y acoplamiento

## Relación de sobredimensionamiento DC/AC

| **Parámetro** | **Valor** |
|---|---|
| Strings por inversor (módulos en serie) | @@INV_PLAN@@ |
| Relación DC/AC | @@INV_RATIO@@ |
| Pérdida anual por recorte | @@INV_CLIPPING@@ % (perfil medio); @@INV_CLIPPING_BOOST@@ % (con irradiancia +@@INV_BOOST_PCT@@ %) |
| Corriente nominal de alterna, total | @@INV_IAC_NOM@@ A (máx. @@INV_IAC_MAX@@ A) |
| Potencia máxima de entrada FV | @@INV_UNIT_PDC_MAX@@ kW por inversor, utilizada al @@INV_DC_USE_PCT@@ % |
| Potencia de continua en frío y despejado | @@INV_COLD_DC@@ kW por inversor (a @@INV_COLD_CELL@@ °C y @@INV_PEAK_IRRADIANCE@@ W/m², sin pérdidas), @@INV_COLD_RELATION@@ de @@INV_UNIT_PDC_MAX@@ kW |

@@INV_COLD_COMMENT@@

@@INV_PEAK_CONDITION@@

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png){ width=80% }

::: {custom-style="Anexo"}
Figura 8. Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores.
:::

@@INV_PEAK_COMMENT@@

## Dimensionamiento del conductor de evacuación

| **Verificación** | **Resultado** |
|---|---|
| Inversores | @@AC_UNITS@@ × @@AC_POWER@@ kW, corriente nominal @@AC_I_NOM@@ A y máxima @@AC_I_MAX@@ A cada uno |
| Corriente de proyecto | @@AC_I_MAX@@ A |
| Sección adoptada | @@AC_SECTION@@ mm² @@AC_SECTION_NOTE@@ |
| Capacidad de corriente (con factores de temperatura y agrupamiento) | @@AC_AMPACITY@@ A@@AC_AMPACITY_NOTE@@ |
| Interruptor termomagnético @@AC_POLES@@ adoptado | @@AC_BREAKER@@ A, curva @@AC_CURVE@@ |
| $I_b \leq I_n \leq I_z$ | @@AC_I_MAX@@ ≤ @@AC_BREAKER@@ ≤ @@AC_AMPACITY@@ A: @@AC_COORDINATION@@@@AC_OVERLOAD@@ |
| Caída de tensión (@@AC_L@@ m) | @@AC_DV_V@@ V = @@AC_DV_PCT@@ % (límite @@AC_DV_LIMIT@@ %): @@AC_DROP_RESULT@@ |

El límite de caída de tensión en alterna es de @@AC_DV_LIMIT@@ %; origen: @@AC_DROP_SOURCE@@.

@@AC_ISOLATION@@

![Caída de tensión del alimentador de @@AC_SECTION@@ mm² con @@AC_I_MAX@@ A según su longitud](./assets/feeder_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figura 9. Caída de tensión del alimentador de @@AC_SECTION@@ mm² con @@AC_I_MAX@@ A según su longitud.
:::

@@AC_FEEDER_COMMENT@@

## Protecciones de los circuitos de alterna

@@AC_BOARD_CONNECTION@@

![@@CLAUSE_AC_DIAGRAM@@](./assets/ac_single_line.png){ width=100% }

::: {custom-style="Anexo"}
Figura 10. @@CLAUSE_AC_DIAGRAM@@.
:::

@@CLAUSE_AC_NOTE@@

# Cortocircuito, canalizaciones, puesta a tierra y comunicaciones

## Verificación de cortocircuito y selectividad de protecciones

### Corriente de cortocircuito presunta

El dispositivo de protección de cabecera del tablero tiene un poder de corte de @@AC_ICC@@ kA @@CLAUSE_AC_ICC_SOURCE@@. @@SC_BASIS@@ El aporte de los inversores es limitado (del orden de @@AC_ICC_FACTOR@@ veces su corriente nominal) y no determina el poder de corte.

### Poder de corte y verificación térmica de los conductores

@@OPEN_SHORT_CIRCUIT@@

### Selectividad de protecciones

@@OPEN_SELECTIVITY@@

## Dimensionamiento de canalizaciones

### Tendido

Los alimentadores van en bandeja metálica desde los inversores a +@@AC_INVERTER_HEIGHT@@ m hasta el tablero, separados de los conductores de continua, y con identificación de circuito en cada extremo. Los conductores de continua recorren los rieles bajo los módulos, sujetos con abrazaderas resistentes a UV.

### Ocupación de las canalizaciones

@@OPEN_RACEWAYS@@

## Puesta a tierra y protección contra el rayo

@@PE_CLAUSE_EARTH_INTRO@@

La protección contra contactos indirectos depende del esquema de conexión a tierra (@@PE_EARTHING@@, @@PE_UNITS@@ inversores): el esquema determina qué dispositivo desconecta la alimentación ante una falla y qué valor de resistencia de puesta a tierra o de impedancia del lazo de falla debe verificarse.

### Red equipotencial y conductores de protección

- Marcos de los módulos y rieles unidos entre sí y a la malla de puesta a tierra con conductor de cobre de al menos @@DC_BONDING_SECTION@@ mm², con puentes en las juntas de dilatación.
@@CLAUSE_AC_EARTH_GRID@@
@@CLAUSE_AC_EARTH_BONDING@@
- Descargadores de sobretensión tipo II en @@AC_GENERATION_BOARD@@.

### Protección diferencial

@@PE_CLAUSE_EARTH_RCD@@

### Resistencia de puesta a tierra

@@PE_CLAUSE_EARTH_FAULT@@

### Evaluación del riesgo por rayo

@@OPEN_LIGHTNING@@

## Comunicaciones, monitoreo y control de inyección

### Medición y control de inyección

@@AC_METERING@@

| **Elemento** | **Valor** |
|---|---|
@@CLAUSE_AC_FLOW@@

### Arquitectura de comunicaciones

@@OPEN_COMMUNICATIONS@@

# Cuadro resumen general de verificaciones

@@SUMMARY_TABLE@@

![Utilización de cada límite verificado](./assets/limit_utilisation.png){ width=90% }

::: {custom-style="Anexo"}
Figura 11. Utilización de cada límite verificado: valor calculado respecto de su límite; las verificaciones abiertas o a medir en obra no se grafican.
:::

# Criterios generales de montaje y seguridad operativa

1. **Tendido de los strings.** Los conductores positivo y negativo de un mismo string se tienden juntos, de modo que ambos terminales queden contiguos y se reduzca la superficie del lazo inductivo.
2. **Ubicación de los inversores.** @@DC_INVERTER_LOCATION@@, a +@@DC_INVERTER_HEIGHT@@ m sobre el nivel de piso, respetando las distancias libres de ventilación y las condiciones de instalación de su manual.
3. **Señalización.** En el tablero de continua, en @@AC_GENERATION_BOARD@@ y en el tablero de conexión se coloca cartelería indeleble que advierte la presencia de dos fuentes de alimentación y la necesidad de aislar ambas antes de intervenir.
4. **Ensayos previos a la puesta en servicio.** Verificación de polaridad y de $V_{oc}$ de cada string, medición de la corriente de cortocircuito, medición de la resistencia de aislación (≥ 1 MΩ a @@DC_VDC_MAX@@ V), comprobación de la continuidad de la equipotencialidad y de los conductores de protección, medición de la resistencia de puesta a tierra y ensayo de disparo de los dispositivos diferenciales.

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Inversores | @@INV_ADOPTED_INVERTERS@@ |
| Potencia de alterna | @@INV_AC_POWER@@ kW nominales (@@INV_AC_POWER_MAX@@ kW máximos) |
| Generador | @@DC_N@@ × @@DC_PMAX@@ Wp = @@DC_KWP@@ kWp |
| Relación DC/AC | @@INV_RATIO@@ |
| Recorte anual de energía | @@INV_CLIPPING@@ % (perfil medio); @@INV_CLIPPING_BOOST@@ % (con irradiancia +@@INV_BOOST_PCT@@ %)@@INV_BOOST_CAVEAT@@ |
| Strings | @@DC_STRING_COUNT@@ (@@DC_PLAN@@) |
| MPPT utilizados | @@DC_MPPT_USED@@ por inversor (de @@DC_MPPT_COUNT@@) |
| Tensión máxima en frío (string de @@DC_NMAX@@) | @@DC_STRING_VOC_COLD@@ V |
| Conductor de continua | Solar @@DC_SECTION@@ mm² Cu, 1,5 kV CC; caída máxima @@DC_WORST_DROP@@ % |
| Fusibles de string | @@DC_FUSE_RESULT@@ |
| Alimentador por inversor | @@AC_CORES@@ × @@AC_SECTION@@ mm² Cu XLPE + PE @@AC_SECTION@@ mm²; caída @@AC_DV_PCT@@ % |
| Protección de alterna por inversor | Interruptor @@AC_POLES@@ @@AC_BREAKER@@ A, curva @@AC_CURVE@@ |
| Medición | @@AC_CT_COUNT@@ CT @@AC_CT@@ A en la acometida |
| Esquema de conexión a tierra | @@PE_EARTHING@@ |
| Protección contra contactos indirectos por inversor | @@PE_CLAUSE_EARTH_DEVICE@@ |
| Resistencia de puesta a tierra máxima | @@PE_RA_MAX@@ Ω |
@@CLAUSE_INV_DATA_ROWS@@

# Cuadro de salidas cerradas hacia FV-MC-03 y FV-MC-04

| **Dato de salida cerrado** | **Valor adoptado** | **Documento destino** |
|---|---|---|
| Modelo y cantidad de módulos ($P_{dc,inst}$) | @@MS_SELECTED_BRAND@@ @@MS_SELECTED_MODEL@@: @@INV_N@@ u (@@INV_KWP@@ kWp) | FV-MC-03 y FV-MC-04 |
| Dimensiones y peso unitario del módulo | @@MS_SELECTED_LENGTH@@ × @@MS_SELECTED_WIDTH@@ × @@MS_SELECTED_THICKNESS@@ mm / @@MS_SELECTED_WEIGHT@@ kg | FV-MC-04 |
| Inversores ($P_{ac,nom}$) | @@INV_UNITS_SHORT@@ (@@INV_AC_POWER@@ kW) | FV-MC-03 |
| Caída de tensión máxima en continua y en alterna | $\Delta V_{cc}$ = @@DC_WORST_DROP@@ % / $\Delta V_{ca}$ = @@AC_DV_PCT@@ % | FV-MC-03 |
| Pérdida de conductores de continua, ponderada por potencia | @@DC_LOSS@@ % | FV-MC-03 |
| Pérdida de conductores de alterna, a corriente nominal | @@AC_LOSS@@ % | FV-MC-03 |

# Conclusiones

@@INV_CONCLUSION@@

@@DC_CONCLUSION@@

@@AC_CONCLUSION@@

@@SUMMARY_VERDICT@@

@@CLAUSE_INV_CONCLUSION@@

La ubicación de los inversores y las longitudes de los strings se confirmarán cuando se defina la posición del tablero de la carga. El esquema @@PE_EARTHING@@ se protege como se describe; un profesional matriculado debe verificar los valores en obra antes de la puesta en servicio.

# Referencias

@@CLAUSE_ED_REFERENCES@@
- Hojas de datos de los inversores @@INV_INVERTER_BRANDS@@ @@INV_INVERTER_MODELS@@ y ficha del módulo @@DC_MODULE_NAME@@.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Generador | @@INV_N@@ módulos de @@INV_MODULE_POWER@@ Wp (@@INV_KWP@@ kWp) |
| Voc / Vmp / Isc / Imp (STC) | @@DC_VOC@@ V / @@DC_VMP@@ V / @@DC_ISC@@ A / @@DC_IMP@@ A |
| Temperatura de diseño | @@DC_T_MIN@@ °C / @@DC_T_MAX@@ °C ambiente |
| Red | @@INV_GRID_SHORT@@ |
@@CLAUSE_INV_ANNEX_REGIME@@
| Carga | @@INV_LOAD_SHORT@@ |
@@CLAUSE_INV_ANNEX_TYPE@@
| Configuración adoptada | @@INV_UNITS_SHORT@@ (@@INV_AC_POWER@@ kW), relación DC/AC @@INV_RATIO@@ |
@@CLAUSE_INV_ANNEX_BATTERY@@
| Rango MPPT | @@DC_MPPT_LOW@@ a @@DC_MPPT_HIGH@@ V (plena carga desde @@DC_VFULL@@ V) |
| Ubicación de los inversores | @@DC_INVERTER_LOCATION@@, +@@DC_INVERTER_HEIGHT@@ m NPT |
| Corriente de cortocircuito presunta | @@SC_SUMMARY@@ |
| Conductor de alterna | Cobre XLPE 0,6/1 kV, @@AC_CORES@@ × @@AC_SECTION@@ mm² + PE |
| Esquema de puesta a tierra | @@PE_EARTHING@@, diferencial de @@PE_RCD_MA@@ mA, $U_L$ = @@PE_TOUCH_V@@ V |

## Anexo B - Evidencia gráfica

### Inversores

![Comparación entre las configuraciones de inversores analizadas](./assets/configuration_comparison.png)

![Potencia de continua del día medio de diciembre y de junio frente a la capacidad de los inversores](./assets/daily_power_curve.png)

@@CLAUSE_INV_FIGURE@@

### Corriente continua

![Agrupación de los @@DC_N@@ módulos en @@DC_STRING_COUNT@@ strings conectados a los inversores](./assets/string_topology.png)

![Tensión del string frente a la ventana de operación del inversor](./assets/voltage_window.png)

![Caída de tensión de cada string con cable de @@DC_SECTION@@ mm²](./assets/string_voltage_drop.png)

### Corriente alterna

![@@CLAUSE_AC_DIAGRAM@@](./assets/ac_single_line.png)

![Caída de tensión del alimentador de @@AC_SECTION@@ mm² con @@AC_I_MAX@@ A según su longitud](./assets/feeder_voltage_drop.png)

### Verificaciones

![Utilización de cada límite verificado](./assets/limit_utilisation.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la selección de los inversores](./assets/inverter_sequence.png)

![Secuencia de cálculo del diseño eléctrico de corriente continua](./assets/dc_sequence.png)

![Secuencia de cálculo del diseño eléctrico de corriente alterna](./assets/ac_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$, $P_{AC}$ | Potencia del generador y potencia de alterna | kWp, kW |
| $r$ | Relación DC/AC | - |
| $n$ | Módulos por string | - |
| $V_{oc}$, $V_{mp}$ | Tensiones del módulo | V |
| $I_{sc}$, $I_{mp}$ | Corrientes del módulo | A |
| $S$ | Sección del conductor | mm² |
| $\Delta V$ | Caída de tensión | % |
| $I_b$, $I_n$, $I_z$ | Corrientes de proyecto, de la protección y del conductor | A |
| $I_{cc}$, $I_{cu}$ | Corriente de cortocircuito y poder de corte | kA |
| $R_A$ | Resistencia de puesta a tierra | Ω |

## Anexo D - Metodología general de cálculo

El diseño eléctrico no se obtiene de la potencia total del generador, sino de la compatibilidad de cada eslabón con el siguiente: el generador con el inversor, cada string con la entrada a la que se conecta, cada conductor con la corriente que transporta y con su protección, cada protección con la corriente de falla que debe interrumpir, y cada masa con el dispositivo que la desconecta ante una falla.

### Objetivo de la metodología

La metodología compara configuraciones alternativas de inversores según la relación entre potencia continua y alterna, el máximo de entrada fotovoltaica y el recorte anual de energía, y adopta la que mejor responde a los requerimientos del proyecto; determina luego el número de módulos por string que respeta los límites de tensión y de corriente del inversor, dimensiona los conductores y protecciones de continua y de alterna que corresponden a esa configuración, y define la protección de las personas según el esquema de conexión a tierra.

### Secuencia general

La secuencia de cálculo de cada parte es la siguiente:

![Secuencia de cálculo de la selección de los inversores](./assets/inverter_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la selección de los inversores.
:::

@@CLAUSE_INV_SEQUENCE@@

![Secuencia de cálculo del diseño eléctrico de corriente continua](./assets/dc_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia de cálculo del diseño eléctrico de corriente continua.
:::

![Secuencia de cálculo del diseño eléctrico de corriente alterna](./assets/ac_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 3. Secuencia de cálculo del diseño eléctrico de corriente alterna.
:::

Cada etapa utiliza los resultados de la anterior: el inversor adoptado fija los límites de entrada; el número de módulos por string define la tensión y la corriente por entrada, que determinan la sección y las protecciones de continua; la corriente de salida de los inversores dimensiona los alimentadores de alterna y sus protecciones; la corriente de cortocircuito fija el poder de corte; y el esquema de conexión a tierra define cómo se protegen las personas.

### Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $P_{DC}$, $P_{AC}$ | Potencia del generador en STC y potencia nominal de alterna | kWp, kW |
| $r$ | Relación DC/AC | - |
| $G_T$ | Irradiancia en el plano del generador | W/m² |
| $T_c$ | Temperatura de celda | °C |
| $k_{DC}$ | Factor de pérdidas de continua | - |
| $\eta$ | Rendimiento europeo del inversor | - |
| $\gamma$, $\gamma_{V_{oc}}$ | Coeficientes de temperatura de la potencia y de la tensión | %/°C |
| $n$ | Módulos por string | - |
| $V_{oc}$, $V_{mp}$ | Tensión de circuito abierto y de máxima potencia | V |
| $I_{sc}$, $I_{mp}$ | Corriente de cortocircuito y de máxima potencia | A |
| $\rho$ | Resistividad del cobre a @@DC_CONDUCTOR_TEMP@@ °C | Ω·mm²/m |
| $L$ | Longitud del circuito | m |
| $S$ | Sección del conductor | mm² |
| $\Delta V$ | Caída de tensión | V, % |
| $I_b$ | Corriente de proyecto de alterna | A |
| $I_n$ | Corriente nominal de la protección | A |
| $I_z$ | Capacidad de corriente del conductor | A |
| $I_2$ | Corriente de funcionamiento convencional | A |
| $R$ | Resistencia del conductor de alterna a 90 °C | Ω/km |
| $I_{cc}$ | Corriente de cortocircuito presunta | kA |
| $I_{cu}$ | Poder de corte último del interruptor | kA |
| $k$ | Factor del material y la aislación del conductor | A·s$^{1/2}$/mm² |
| $R_A$ | Resistencia de puesta a tierra de las masas | Ω |
| $I_{\Delta n}$ | Corriente diferencial nominal | A |
| $U_L$ | Tensión de contacto límite convencional | V |
| $N_g$ | Densidad de descargas a tierra | 1/(km²·año) |
| $R_1$, $R_T$ | Riesgo de pérdida de vidas humanas y riesgo tolerable | 1/año |

### Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Relación DC/AC | Dimensionamiento del inversor |
| Perfil horario del día medio | Estimación del recorte de potencia |
| Corrección de tensión por temperatura | Tensión del módulo en frío y en calor |
| $I_b \leq I_n \leq I_z$ | Coordinación entre protección y conductor de alterna |
| $I_{cu} \geq I_{cc}$ | Poder de corte de las protecciones |
| Esquema de conexión a tierra | Dispositivo de protección contra contactos indirectos |
| Evaluación del riesgo por rayo | Necesidad de protección contra el rayo |
@@CLAUSE_INV_METHOD@@

El perfil horario se obtiene con el modelo de transposición de la memoria FV-MC-01 y se complementa con un caso de irradiancia instantánea @@INV_BOOST_PCT@@ % mayor, que representa el efecto de reflexión de nubes (origen del valor: @@INV_BOOST_SOURCE@@). Las verificaciones de tensión adoptan las temperaturas más desfavorables de cada caso, y el límite de caída de tensión de alterna del @@AC_DV_LIMIT@@ % asegura el rendimiento del sistema.

### Formulación de los cálculos

#### Relación DC/AC y recorte de potencia

$$ r = \frac{P_{DC,STC}}{P_{AC,nominal}} $$

Donde:

- $r$: relación DC/AC, que vale **@@INV_RATIO@@**, con un máximo admitido de @@INV_MAX_DC_AC@@.
- $P_{DC,STC}$: potencia del generador en condiciones estándar de ensayo, @@INV_KWP@@ kWp.
- $P_{AC,nominal}$: potencia nominal de alterna de los inversores, @@INV_AC_POWER@@ kW.

Se verifica además que $P_{DC,STC} \leq P_{DC,máx}$ del inversor. Se estima el perfil horario medio de cada mes (inclinación de @@INV_TILT@@°, acimut de @@INV_AZIMUTH@@°); la potencia continua en cada hora es

$$ P_{DC} = N \cdot P_{STC} \cdot \frac{G_T}{1000}\left[1 + \frac{\gamma}{100}(T_c - 25)\right] \cdot k_{DC} $$

Donde:

- $P_{DC}$: potencia de continua del generador en cada hora, en kW.
- $N$: cantidad de módulos, @@INV_N@@.
- $P_{STC}$: potencia de cada módulo en condiciones estándar de ensayo, @@INV_MODULE_POWER@@ Wp.
- $G_T$: irradiancia sobre el plano del generador en cada hora, en W/m².
- $\gamma$: coeficiente de temperatura de la potencia del módulo, @@DC_G_PMAX@@ %/°C.
- $T_c$: temperatura de celda en cada hora, en °C.
- $k_{DC}$: factor de las pérdidas de continua (suciedad, desajuste, cables de continua y otras, de acuerdo con el criterio de proyecto), @@INV_K_DC@@.

Se adopta un rendimiento del inversor de @@INV_EFFICIENCY@@ %. La potencia de alterna se limita a la potencia nominal del equipo y la de entrada a su máximo de continua. El perfil medio no contiene los picos por reflexión de nubes, por lo que el caso con irradiancia @@INV_BOOST_PCT@@ % mayor se presenta como sensibilidad: no es una cota superior del recorte en los picos.

#### Longitud del string

Máximo por tensión (condición de frío) y mínimo por el rango de operación (condición de calor):

$$ n_{máx} \leq \frac{V_{dc,máx}}{V_{oc,frío}} \qquad n_{máx} \leq \frac{V_{MPPT,máx}}{V_{mp,frío}} \qquad n_{mín} \geq \frac{V_{MPPT,plena\ carga,mín}}{V_{mp,caliente}} $$

Donde:

- $n_{máx}$ y $n_{mín}$: cantidad máxima y mínima de módulos por string, @@DC_N_MAX@@ y @@DC_N_MIN_FULL@@.
- $V_{dc,máx}$: tensión máxima de entrada del inversor, @@DC_VDC_MAX@@ V.
- $V_{oc,frío}$: tensión de circuito abierto del módulo a la temperatura mínima, @@DC_VOC_COLD@@ V.
- $V_{MPPT,máx}$: tensión máxima del rango de seguimiento del punto de máxima potencia, @@DC_MPPT_HIGH@@ V.
- $V_{mp,frío}$: tensión de máxima potencia del módulo a la temperatura mínima, @@DC_VMP_COLD@@ V.
- $V_{MPPT,plena\ carga,mín}$: tensión mínima de entrada a plena carga del inversor, @@DC_VFULL@@ V.
- $V_{mp,caliente}$: tensión de máxima potencia del módulo a la temperatura máxima de celda, @@DC_VMP_HOT@@ V.

#### Conductores de continua

$$ \Delta V = \frac{I_{mp} \cdot \rho \cdot L}{S} \qquad \Delta V\,[\%] = \frac{\Delta V}{n \cdot V_{mp}} \cdot 100 \qquad I_{diseño} = @@DC_CURRENT_FACTOR@@ \cdot I_{sc} = @@DC_ISC_DESIGN@@\;A \qquad I_{z} = I_{z,30°C} \cdot k_T $$

Donde:

- $\Delta V$: caída de tensión del string, en V y en porcentaje de su tensión.
- $I_{mp}$: corriente del módulo en el punto de máxima potencia, @@DC_IMP@@ A.
- $\rho$: resistividad del cobre a @@DC_CONDUCTOR_TEMP@@ °C, @@DC_RHO@@ Ω·mm²/m, obtenida de su valor a 20 °C, $\rho_{20}$ = @@DC_RHO20@@ Ω·mm²/m, con $\rho_T = \rho_{20}\,(234{,}5 + T)/(234{,}5 + 20)$ (IEC 60228, cobre).
- $L$: longitud total del circuito, ida y vuelta, en m.
- $S$: sección del conductor, en mm².
- $n$: cantidad de módulos del string.
- $V_{mp}$: tensión del módulo en el punto de máxima potencia, @@DC_VMP@@ V.
- $I_{sc}$: corriente de cortocircuito del módulo, @@DC_ISC@@ A.
- $I_{z,30°C}$ y $k_T$: capacidad de corriente de tabla del conductor y su factor por la temperatura ambiente.

#### Alimentadores de alterna

La corriente de proyecto $I_b$ es la corriente máxima de alterna del inversor. Coordinación entre protección y conductor:

$$ I_b \leq I_n \leq I_z \qquad I_2 \leq @@AC_OVERLOAD_FACTOR@@\,I_z $$

Donde:

- $I_b$: corriente de proyecto del circuito, @@AC_I_MAX@@ A.
- $I_n$: corriente nominal del interruptor, @@AC_BREAKER@@ A.
- $I_z$: capacidad de corriente del conductor en las condiciones de la obra, @@AC_AMPACITY@@ A.
- $I_2$: corriente convencional de actuación del interruptor.

($I_2$ convencional del interruptor y límite de la norma: @@AC_OVERLOAD_SOURCE@@).

@@AC_DROP_TITLE@@:

$$ \Delta V = @@AC_DROP_FACTOR@@\cdot I_b \cdot L \cdot R \qquad \Delta V\,[\%] = \frac{\Delta V}{@@AC_LINE_VOLTAGE@@}\cdot 100 $$

Donde:

- $\Delta V$: caída de tensión del alimentador, @@AC_DV_V@@ V, es decir @@AC_DV_PCT@@ %.
- $I_b$: corriente de proyecto, @@AC_I_MAX@@ A.
- $L$: longitud del alimentador, @@AC_L@@ m.
- $R$: resistencia del conductor a @@AC_R_TEMP@@ °C, @@AC_RESISTANCE@@ Ω/km.

#### Cortocircuito

El poder de corte de cada interruptor debe ser al menos la corriente de cortocircuito presunta en su punto de instalación, y la energía específica que deja pasar no debe superar la que soporta el conductor:

$$ I_{cu} \geq I_{cc} \qquad I^2 t \leq k^2 S^2 $$

Donde:

- $I_{cu}$: poder de corte último del interruptor.
- $I_{cc}$: corriente de cortocircuito presunta en el punto de instalación, @@AC_ICC@@ kA.
- $I^2 t$: energía específica que deja pasar el interruptor durante la falla.
- $k$: constante del conductor, según su material y su aislación.
- $S$: sección del conductor, @@AC_SECTION@@ mm².

#### Puesta a tierra

En el esquema TT la resistencia de puesta a tierra de las masas debe cumplir $R_A \leq U_L / I_{\Delta n}$. Los demás esquemas no usan este criterio: la memoria indica en su lugar lo que debe verificarse.
