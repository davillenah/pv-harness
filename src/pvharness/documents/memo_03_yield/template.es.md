<!--
Memoria FV-MC-03: producción energética y rendimiento. Documento escrito con los marcadores del módulo de
producción (energy-yield); las pérdidas del plano y la sombra entre filas se desarrollan en FV-MC-01. La plantilla no
contiene datos del proyecto, solo marcadores.
-->

# Objeto y alcance

## Objeto

@@CLAUSE_PURPOSE@@

La memoria establece la metodología, los parámetros solarimétricos y los resultados de la simulación energética de la planta: la energía esperada en el punto de conexión, el rendimiento específico, el índice de desempeño (Performance Ratio) según IEC 61724-1, su incertidumbre y la evolución de la producción a lo largo de la vida útil.

La producción esperada de un sistema fotovoltaico no es un valor único: depende de la irradiación del año, de la temperatura, de las pérdidas del sistema y del envejecimiento de los módulos. Por este motivo, además del valor central (P50), se determinan valores de producción con mayores probabilidades de ser superados, que resultan relevantes para el análisis de riesgo.

@@CLAUSE_CONTEXT@@

## Alcance

La memoria abarca la cadena de pérdidas desde la irradiación sobre el plano del generador hasta la energía en el punto de conexión, incluidas las pérdidas del plano (ángulo de incidencia y obstáculos) y la sombra entre filas. No comprende:

- la evaluación económica;
@@CLAUSE_STORAGE@@
- las simulaciones horarias de detalle;
- la determinación del recurso solar, que se desarrolla en la memoria de recurso solar (FV-MC-01).

# Normativa y documentación asociada

| **Referencia** | **Aplicación** |
|---|---|
| IEC 61724-1 | Desempeño de sistemas fotovoltaicos: indicadores $Y_r$, $Y_f$ y $PR$ |
| IEC 61853-1 / IEC 61853-2 | Desempeño de módulos fotovoltaicos y calificación energética |
| Modelo de cálculo | Harness de ingeniería fotovoltaica: modelo mensual de Performance Ratio con pérdida térmica mes a mes, contrastado con pvlib |
| Base de datos meteorológicos | @@DATABASE@@, medias mensuales publicadas por la memoria de recurso solar (FV-MC-01) |

# Datos de entrada

Los datos de partida son salidas cerradas de las memorias FV-MC-01 (recurso solar, geometría y pérdidas del plano) y FV-MC-02 (diseño eléctrico), complementadas con las hipótesis de pérdidas, incertidumbre y degradación del proyecto.

| **Parámetro de entrada** | **Origen** | **Valor adoptado** |
|---|---|---|
| Irradiación anual en el plano del generador ($H_{POA}$) | FV-MC-01 | @@ANNUAL_PLANE@@ kWh/m²·año |
| Pérdida por ángulo de incidencia | FV-MC-01 | @@INC_INCIDENCE_LOSS@@ % |
| Pérdida anual por sombra entre filas | FV-MC-01 | @@ROW_ANNUAL_LOSS@@ % |
| Incertidumbre del recurso solar ($\sigma_{irr}$) | FV-MC-01 | @@SIG_IRRADIANCE@@ % |
| Potencia pico instalada ($P_{STC}$) | FV-MC-02 | @@KWP@@ kWp (@@N@@ módulos de @@PMAX@@ Wp) |
| Potencia nominal de alterna ($P_{ac,nom}$) | FV-MC-02 | @@AC_KW@@ kW (@@INVERTERS@@) |
| Relación DC/AC | FV-MC-02 | @@RATIO@@ |
| Pérdida de conductores de continua, ponderada por potencia | FV-MC-02 | @@CABLE_LOSS_DC@@ % |
| Pérdida de conductores de alterna, a corriente nominal | FV-MC-02 | @@CABLE_LOSS_AC@@ % |

## Configuración del sistema

| **Parámetro** | **Valor** |
|---|---|
| Potencia del generador ($P_{STC}$) | @@KWP@@ kWp (@@N@@ módulos de @@PMAX@@ Wp) |
| Potencia nominal de alterna | @@AC_KW@@ kW (@@INVERTERS@@) |
| Relación DC/AC | @@RATIO@@ |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Paso entre filas | @@ROW_PITCH@@ m |
| Irradiación anual en el plano del generador | @@ANNUAL_PLANE@@ kWh/m² |
| Degradación del módulo (hipótesis de diseño) | @@DEGRADATION_FIRST@@ % el primer año y @@DEGRADATION_ANNUAL@@ % anual a partir del segundo |

@@OPEN_BIFACIAL@@

# Producción energética del primer año

La energía entregada resulta de aplicar, en cascada, los factores de pérdida desde la irradiación sobre el plano del generador hasta el punto de conexión.

### Pérdidas del plano (FV-MC-01)

La pérdida por ángulo de incidencia es de **@@INC_INCIDENCE_LOSS@@ %** y la pérdida anual por sombra entre filas, de **@@ROW_ANNUAL_LOSS@@ %**; ambas se desarrollan en la memoria FV-MC-01 y entran en la cascada siguiente. @@INC_OBSTACLES@@

### Cascada de pérdidas y Performance Ratio

@@TABLE_LOSSES@@

@@INVERTER_CURVE@@

@@TABLE_PR@@

![Cascada de pérdidas que determina el Performance Ratio anual](./assets/pr_losses.png){ width=75% }

::: {custom-style="Anexo"}
Figura 4. Cascada de pérdidas que determina el Performance Ratio anual.
:::

### Otras pérdidas del módulo y de la operación

- **Irradiancia baja.** @@OPEN_LOW_LIGHT@@
- **Degradación inducida por la luz y calidad del módulo.** @@OPEN_LID_QUALITY@@
- **Indisponibilidad y consumo auxiliar.** @@OPEN_AVAILABILITY@@

# Indicadores de rendimiento y balance mensual

## Potencia máxima efectiva

En condiciones frías y despejadas (celda a @@COLD_CELL@@ °C y @@PEAK_IRRADIANCE@@ W/m²) el generador entrega hasta @@PEAK_DC_KW@@ kW en continua; con el rendimiento del inversor y las pérdidas de alterna, la potencia efectiva en alterna es de **@@EFFECTIVE_KW@@ kW**, frente a los @@AC_KW@@ kW nominales de los inversores. Con una irradiancia instantánea @@BOOST_PCT@@ % mayor (reflexión de nubes) la potencia efectiva sería de @@EFFECTIVE_BOOST_KW@@ kW, @@BOOST_COMMENT@@

## Producción energética del año 1

### Balance energético mensual (P50)

@@TABLE_PRODUCTION@@

El generador entrega entre @@WORST_DAY_KWH@@ kWh/día (@@WORST_MONTH@@) y @@BEST_DAY_KWH@@ kWh/día (@@BEST_MONTH@@).@@CURTAILMENT@@

Esta producción resulta del modelo mensual de Performance Ratio con cada pérdida listada antes. La energía anual de la selección de equipos (FV-MC-02) proviene de perfiles horarios del día medio con un único factor de continua, solo para comparar configuraciones de inversores: ambas cifras tienen bases distintas y no se espera que coincidan.

![Producción mensual esperada del generador (P50)](./assets/monthly_production.png){ width=80% }

::: {custom-style="Anexo"}
Figura 5. Producción mensual esperada del generador (P50).
:::

### Indicadores de desempeño (IEC 61724-1)

@@MEMO_INDICATOR_TABLE@@

En el año, el rendimiento de referencia es $Y_r$ = @@MEMO_YR@@ kWh/kWp, el rendimiento final $Y_f$ = @@MEMO_YF@@ kWh/kWp y el Performance Ratio $PR$ = @@MEMO_PR_IEC@@ %.

@@OPEN_DC_ENERGY@@

![Rendimientos de referencia y final y Performance Ratio mensual](./assets/performance_indicators.png){ width=85% }

::: {custom-style="Anexo"}
Figura 6. Rendimientos de referencia y final y Performance Ratio mensual.
:::

# Escenarios probabilísticos y proyección a @@YEARS@@ años

## Incertidumbre y niveles de excedencia

La incertidumbre combinada es $\sigma$ = @@SIGMA@@ % (suma cuadrática del recurso solar, @@SIG_IRRADIANCE@@ %; el modelo, @@SIG_MODEL@@ %; las pérdidas, @@SIG_LOSSES@@ %; y la variabilidad interanual, @@SIG_YEAR@@ %). Cada nivel resulta $E_{Pxx} = E_{P50}\,(1 - z\,\sigma)$ con la distribución normal: @@EXCEEDANCE_Z@@.

@@TABLE_EXCEEDANCE@@

![Producción anual según la probabilidad de excedencia](./assets/exceedance_probabilities.png){ width=70% }

::: {custom-style="Anexo"}
Figura 7. Producción anual según la probabilidad de excedencia.
:::

## Degradación y producción a @@YEARS@@ años

@@TABLE_DEGRADATION@@

@@DEGRADATION_NOTE@@

La energía acumulada a @@YEARS@@ años es de @@ACCUMULATED_KWH@@ kWh, con un promedio de @@AVERAGE_KWH@@ kWh/año.

![Evolución de la producción anual por degradación de los módulos](./assets/degradation.png){ width=75% }

::: {custom-style="Anexo"}
Figura 8. Evolución de la producción anual por degradación de los módulos.
:::

@@OPEN_CO2@@

## Sensibilidad al Performance Ratio

@@TABLE_SENSITIVITY@@

@@CLAUSE_TITLE@@

@@LOAD_COMMENT@@

@@TABLE_WINDOWS@@

@@TABLE_COVERAGE@@

@@LOAD_BALANCE@@

@@CLAUSE_NOTE@@

![Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso](./assets/load_coverage.png){ width=75% }

::: {custom-style="Anexo"}
Figura 9. Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso.
:::

![Energía aprovechada según las horas diarias de operación de la carga](./assets/self_use.png){ width=75% }

::: {custom-style="Anexo"}
Figura 10. Energía aprovechada según las horas diarias de operación de la carga.
:::

> **Nota.** El perfil de uso de la carga es desconocido. La curva debe ajustarse cuando se disponga de la curva de carga real; un uso concentrado en el mediodía aprovecha casi toda la energía generada.

# Resumen de resultados

| **Parámetro** | **Valor** |
|---|---|
| Potencia máxima efectiva en alterna | @@EFFECTIVE_KW@@ kW |
| Performance Ratio real (con recorte) | @@PR@@ |
| Producción anual P50 (antes de la degradación) | @@E0@@ kWh |
| Producción específica ($Y_f$) | @@YIELD@@ kWh/kWp·año |
| Factor de capacidad (CA, @@AC_KW@@ kW) | @@CAPACITY_FACTOR@@ % |
| Producción anual P90 | @@P90@@ kWh |
| Producción en el año @@YEARS@@ | @@LAST_YEAR_KWH@@ kWh |
| Producción acumulada en @@YEARS@@ años | @@ACCUMULATED_KWH@@ kWh |
| Mes de mayor / menor producción | @@BEST_MONTH_TITLE@@ (@@BEST_MONTH_KWH@@ kWh) / @@WORST_MONTH_TITLE@@ (@@WORST_MONTH_KWH@@ kWh) |
| Pérdida por ángulo de incidencia | @@INC_INCIDENCE_LOSS@@ % |
| Pérdida por sombra entre filas | @@ROW_ANNUAL_LOSS@@ % |

# Conclusiones

1. **Desempeño esperado.** El generador de @@KWP@@ kWp produce @@E0@@ kWh por año antes de la degradación de los módulos (P50), con un Performance Ratio real de @@PR@@ y una producción específica de @@YIELD@@ kWh/kWp·año; el valor de P90 es @@P90@@ kWh. La producción mensual varía entre @@WORST_MONTH_KWH@@ kWh (@@WORST_MONTH@@) y @@BEST_MONTH_KWH@@ kWh (@@BEST_MONTH@@).
2. **Pérdidas del plano y de las filas.** La pérdida anual por ángulo de incidencia es de @@INC_INCIDENCE_LOSS@@ %. @@INC_OBSTACLES@@ @@ROW_CONCLUSION@@
3. **Aprovechamiento.** La energía aprovechada depende del perfil de uso de la carga, que es el dato pendiente para cerrar esta evaluación.
4. **Limpieza.** El plan de limpieza de los módulos debe sostener la pérdida por suciedad adoptada en la cascada de pérdidas; la frecuencia de lavado no se calcula en esta memoria.
5. **Verificación en la puesta en servicio.** El Performance Ratio se verifica según IEC 61724-1 con un piranómetro calibrado en el plano del generador y la temperatura de la cara posterior del módulo, y se compara con el valor de esta memoria.
6. **Aspectos abiertos.** @@MEMO_OPEN_SUMMARY@@

# Referencias

- IEC 61724-1. *Photovoltaic system performance – Monitoring*.
- IEC 61853. *Photovoltaic module performance testing and energy rating*.
- Souka, A. F. y Safwat, H. H. (1966). *Determination of the optimum orientations for the double-exposure, flat-plate collector and its reflectors*. Solar Energy 10(4): modelo ASHRAE del modificador del ángulo de incidencia.
- IEC 61215-2. *Terrestrial photovoltaic (PV) modules – Design qualification and type approval – Test procedures*: NMOT del módulo.
- Memorias FV-MC-01 y FV-MC-02 de este proyecto.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Potencia del generador | @@KWP@@ kWp |
| Irradiación anual en el plano | @@ANNUAL_PLANE@@ kWh/m² |
| Performance Ratio | @@PR@@ |
| Producción anual P50 | @@E0@@ kWh |
| Incertidumbre combinada | @@SIGMA@@ % |
| Degradación | @@DEGRADATION_FIRST@@ % el primer año y @@DEGRADATION_ANNUAL@@ % anual desde el segundo |

## Anexo B - Evidencia gráfica

### Recurso y desempeño

![Rendimientos de referencia y final y Performance Ratio mensual](./assets/performance_indicators.png)

### Pérdidas

![Cascada de pérdidas que determina el Performance Ratio anual](./assets/pr_losses.png)

### Producción

![Producción mensual esperada del generador (P50)](./assets/monthly_production.png)

![Producción anual según la probabilidad de excedencia](./assets/exceedance_probabilities.png)

### Degradación y aprovechamiento

![Evolución de la producción anual por degradación de los módulos](./assets/degradation.png)

![Energía aprovechada según las horas diarias de operación de la carga](./assets/self_use.png)

![Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso](./assets/load_coverage.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la producción de energía](./assets/production_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $E$ | Energía producida | kWh |
| $P_{STC}$ | Potencia pico | kWp |
| $Y_r$, $Y_f$ | Rendimientos de referencia y final | kWh/kWp |
| PR | Performance Ratio | - |
| $\sigma$ | Incertidumbre combinada | % |
| $z$ | Factor de excedencia | - |
| $D$ | Degradación anual | %/año |

## Anexo D - Metodología de cálculo

La evaluación de la producción integra el recurso solar, el rendimiento del sistema y las incertidumbres propias de cada etapa del cálculo.

### Objetivo de la metodología

La metodología determina la producción esperada y su incertidumbre, proyecta la degradación en el tiempo y estima la energía realmente aprovechada frente a un consumo variable.

### Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la producción de energía](./assets/production_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia de cálculo de la producción de energía.
:::

Cada etapa utiliza resultados anteriores: las pérdidas del plano y la sombra entre filas entran en la cascada de pérdidas, la producción mensual alimenta el análisis de incertidumbre y de degradación, y el perfil de uso de la carga determina la fracción aprovechable.

### Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $E$ | Energía producida | kWh |
| $P_{STC}$ | Potencia del generador en STC | kWp |
| $H_{POA}$, $\bar H_T$ | Irradiación en el plano del generador (mensual, media diaria) | kWh/m² |
| $Y_r$ | Rendimiento de referencia | kWh/kWp |
| $Y_f$ | Rendimiento final | kWh/kWp |
| PR | Performance Ratio | - |
| $\theta$ | Ángulo de incidencia | ° |
| $b_0$ | Coeficiente del modelo de incidencia | - |
| $\sigma$ | Incertidumbre combinada | % |
| $z$ | Factor de la probabilidad de excedencia | - |
| $D$ | Degradación anual | %/año |

### Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| IEC 61724-1 | Indicadores de desempeño |
| Modelo ASHRAE de incidencia | Pérdida por ángulo de incidencia |
| Ángulo de perfil del Sol sobre filas paralelas | Sombra entre filas |
| Combinación cuadrática de incertidumbres | Niveles de excedencia declarados (P50, P75, P90) |
| Degradación lineal | Producción a @@YEARS@@ años |
| Perfil diario senoidal | Energía aprovechada según el uso de la carga |

Los valores de incertidumbre y de degradación son hipótesis de diseño y deben contrastarse con datos medidos y con la garantía del fabricante.

### Formulación de los cálculos

#### Indicadores de desempeño (IEC 61724-1)

$$ Y_r = \frac{H_{POA}}{G_{STC}} \qquad Y_f = \frac{E}{P_{STC}} \qquad PR = \frac{Y_f}{Y_r} = \frac{E}{P_{STC} \cdot H_{POA} / G_{STC}} $$

Donde:

- $Y_r$: rendimiento de referencia, @@MEMO_YR@@ kWh/kWp.
- $H_{POA}$: irradiación anual sobre el plano del generador, @@ANNUAL_PLANE@@ kWh/m².
- $G_{STC}$: irradiancia de referencia, 1 kW/m², de modo que $Y_r$ en kWh/kWp coincide con la irradiación en el plano en kWh/m².
- $Y_f$: rendimiento final, @@MEMO_YF@@ kWh/kWp.
- $E$: energía anual entregada por el sistema, en kWh.
- $P_{STC}$: potencia del generador en condiciones estándar de ensayo, @@KWP@@ kWp.
- $PR$: Performance Ratio, @@MEMO_PR_IEC@@ %.

#### Pérdidas y Performance Ratio

La energía mensual se calcula con la irradiación en el plano del generador y un Performance Ratio mensual que combina las pérdidas térmicas, calculadas mes a mes, con las pérdidas restantes, en forma multiplicativa:

$$ E_m = P_{STC} \cdot \bar H_{T,m} \cdot d_m \cdot PR_m \qquad PR_m = (1 - L_{t,m}) \prod_i (1 - L_i) $$

Donde:

- $E_m$: energía del mes $m$, en kWh.
- $P_{STC}$: potencia del generador, @@KWP@@ kWp.
- $\bar H_{T,m}$: irradiación diaria media del mes sobre el plano del generador, en kWh/m².
- $d_m$: cantidad de días del mes.
- $PR_m$: Performance Ratio del mes.
- $L_{t,m}$: pérdida térmica del mes.
- $L_i$: cada una de las demás pérdidas, de la tabla de pérdidas.

La pérdida térmica se obtiene con la temperatura de celda $T_c = T_{amb} + @@DAY_RISE@@ + \frac{NMOT - 20}{800} \cdot G_{op}$ y el coeficiente de potencia de −@@GAMMA@@ %/°C, con NMOT = @@NOCT@@ °C. Es el modelo NMOT de la memoria del recurso solar; aquí se aplica a la jornada media de cada mes, ponderada por la irradiancia de cada hora, con una sobreelevación de @@DAY_RISE@@ °C declarada para la jornada media, y allí a la condición extrema de diseño con la sobreelevación del montaje de las bases de diseño.

Las pérdidas por sombras y por ángulo de incidencia provienen @@MEMO_LOSS_SOURCE@@; las de conductores de continua y de alterna, de FV-MC-02 (ingeniería de continua e ingeniería de alterna); el rendimiento y el recorte por límite de potencia, de FV-MC-02 (selección de equipos). Las pérdidas por suciedad y desajuste son criterios de proyecto.

#### Incertidumbre

Las componentes se combinan de forma cuadrática:

$$ \sigma = \sqrt{\sigma_{irr}^2 + \sigma_{mod}^2 + \sigma_{perd}^2 + \sigma_{var}^2} \qquad E_{Pxx} = E_{P50}\,(1 - z\,\sigma) $$

Donde:

- $\sigma$: incertidumbre combinada, @@SIGMA@@ %.
- $\sigma_{irr}$, $\sigma_{mod}$, $\sigma_{perd}$ y $\sigma_{var}$: incertidumbres del recurso solar, del modelo, de las pérdidas y de la variabilidad interanual, de la tabla siguiente.
- $E_{P50}$: producción anual con probabilidad de excedencia del 50 %, @@E0@@ kWh.
- $E_{Pxx}$: producción anual con probabilidad de excedencia xx.
- $z$: valor de la distribución normal para esa probabilidad.

| **Componente** | **Incertidumbre [%]** |
|---|:---:|
| Recurso solar (base @@DATABASE@@) | @@SIG_IRRADIANCE@@ |
| Modelo de transposición y de módulo | @@SIG_MODEL@@ |
| Pérdidas supuestas | @@SIG_LOSSES@@ |
| Variabilidad interanual | @@SIG_YEAR@@ |
| **Total** | **@@SIGMA@@** |

#### Degradación

$$ E(n) = E_0 \left[1 - d_1 - d_{anual}\,(n - 1)\right] $$

Donde:

- $E(n)$: producción del año $n$, en kWh.
- $E_0$: producción P50 antes de la degradación, @@E0@@ kWh.
- $d_1$: degradación del primer año, @@DEGRADATION_FIRST@@ %.
- $d_{anual}$: degradación de cada año siguiente, @@DEGRADATION_ANNUAL@@ %.
