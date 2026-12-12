<!--
Memoria de cálculo de producción energética y rendimiento (yield assessment). Reemplaza a las memorias de producción
de energía, de pérdidas del plano por incidencia y obstáculos, y de sombras entre filas, que son sus partes. La
plantilla no contiene datos del proyecto, solo marcadores. Los aspectos del modelo cuyo método todavía no existe en el
harness se completan con un marcador OPEN_..., que los declara abiertos (backlog CHG-212).
-->

# Introducción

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

# Normativa y herramientas de referencia

| **Referencia** | **Aplicación** |
|---|---|
| IEC 61724-1 | Desempeño de sistemas fotovoltaicos: indicadores $Y_r$, $Y_f$ y $PR$ |
| IEC 61853-1 / IEC 61853-2 | Desempeño de módulos fotovoltaicos y calificación energética |
| Modelo de cálculo | Harness de ingeniería fotovoltaica: modelo mensual de Performance Ratio con pérdida térmica mes a mes, contrastado con pvlib |
| Base de datos meteorológicos | @@DATABASE@@, medias mensuales publicadas por la memoria de recurso solar (FV-MC-01) |

# Datos de diseño

Los datos de partida provienen de las memorias de recurso solar, implantación y diseño eléctrico integral, y se complementan con las hipótesis de pérdidas, incertidumbre y degradación del proyecto.

## Emplazamiento y recurso solar

### Ubicación del proyecto

| **Parámetro** | **Valor** | **Unidad** |
|---|---|---|
| Latitud | @@MEMO_LATITUDE@@ | ° |
| Longitud | @@MEMO_LONGITUDE@@ | ° |
| Albedo del entorno | @@MEMO_ALBEDO@@ | - |

### Recurso solar mensual y temperatura ambiente

Valores medios mensuales de la base de datos seleccionada, tal como los publica la memoria de recurso solar:

@@MEMO_RESOURCE_TABLE@@

@@OPEN_WIND@@

![Recurso solar mensual y temperatura ambiente](./assets/monthly_resource.png){ width=85% }

::: {custom-style="Anexo"}
Figura 1. Recurso solar mensual y temperatura ambiente.
:::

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

# Metodología general de cálculo

La evaluación de la producción integra el recurso solar, el rendimiento del sistema y las incertidumbres propias de cada etapa del cálculo.

## Objetivo de la metodología

La metodología determina la producción esperada y su incertidumbre, proyecta la degradación en el tiempo y estima la energía realmente aprovechada frente a un consumo variable.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la producción de energía](./assets/production_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia de cálculo de la producción de energía.
:::

Cada etapa utiliza resultados anteriores: las pérdidas del plano y la sombra entre filas entran en la cascada de pérdidas, la producción mensual alimenta el análisis de incertidumbre y de degradación, y el perfil de uso de la carga determina la fracción aprovechable.

## Variables empleadas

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

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| IEC 61724-1 | Indicadores de desempeño |
| Modelo ASHRAE de incidencia | Pérdida por ángulo de incidencia |
| Ángulo de perfil del Sol sobre filas paralelas | Sombra entre filas |
| Combinación cuadrática de incertidumbres | Niveles de excedencia declarados (P50, P75, P90) |
| Degradación lineal | Producción a @@YEARS@@ años |
| Perfil diario senoidal | Energía aprovechada según el uso de la carga |

Los valores de incertidumbre y de degradación son hipótesis de diseño y deben contrastarse con datos medidos y con la garantía del fabricante.

## Formulación de los cálculos

### Indicadores de desempeño (IEC 61724-1)

$$ Y_r = \frac{H_{POA}}{G_{STC}} \qquad Y_f = \frac{E}{P_{STC}} \qquad PR = \frac{Y_f}{Y_r} = \frac{E}{P_{STC} \cdot H_{POA} / G_{STC}} $$

con $G_{STC}$ = 1 kW/m², de modo que $Y_r$ en kWh/kWp coincide con la irradiación en el plano en kWh/m².

### Pérdidas y Performance Ratio

La energía mensual se calcula con la irradiación en el plano del generador y un Performance Ratio mensual que combina las pérdidas térmicas, calculadas mes a mes, con las pérdidas restantes, en forma multiplicativa:

$$ E_m = P_{STC} \cdot \bar H_{T,m} \cdot d_m \cdot PR_m \qquad PR_m = (1 - L_{t,m}) \prod_i (1 - L_i) $$

La pérdida térmica se obtiene con la temperatura de celda $T_c = T_{amb} + @@DAY_RISE@@ + \frac{NMOT - 20}{800} \cdot G_{op}$ y el coeficiente de potencia de −@@GAMMA@@ %/°C, con NMOT = @@NOCT@@ °C. Es el modelo NMOT de la memoria del recurso solar; aquí se aplica a la jornada media de cada mes, ponderada por la irradiancia de cada hora, con una sobreelevación de @@DAY_RISE@@ °C declarada para la jornada media, y allí a la condición extrema de diseño con la sobreelevación del montaje de las bases de diseño.

Las pérdidas por sombras y por ángulo de incidencia provienen @@MEMO_LOSS_SOURCE@@; las de conductores de continua y de alterna, de FV-MC-02 (partes I y II); el rendimiento y el recorte por límite de potencia, de FV-MC-02 (selección de equipos). Las pérdidas por suciedad y desajuste son criterios de proyecto.

### Ángulo de incidencia

Se aplica el modelo ASHRAE a la radiación directa de cada hora del día medio de cada mes, y la pérdida se refiere a la irradiación total sobre el plano:

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

### Sombra entre filas

Se consideran filas largas y paralelas sobre una superficie horizontal, con un módulo en profundidad. Para el día medio de cada mes se calcula, hora por hora, la parte inclinada de una fila que queda a la sombra de la anterior según el ángulo de perfil del Sol, y se descuenta la radiación directa de esa parte. La primera fila no recibe sombra.

### Incertidumbre

Las componentes se combinan de forma cuadrática:

$$ \sigma = \sqrt{\sigma_{irr}^2 + \sigma_{mod}^2 + \sigma_{perd}^2 + \sigma_{var}^2} \qquad E_{Pxx} = E_{P50}\,(1 - z\,\sigma) $$

| **Componente** | **Incertidumbre [%]** |
|---|:---:|
| Recurso solar (base @@DATABASE@@) | @@SIG_IRRADIANCE@@ |
| Modelo de transposición y de módulo | @@SIG_MODEL@@ |
| Pérdidas supuestas | @@SIG_LOSSES@@ |
| Variabilidad interanual | @@SIG_YEAR@@ |
| **Total** | **@@SIGMA@@** |

### Degradación

$$ E(n) = E_0 \left[1 - d_1 - d_{anual}\,(n - 1)\right] $$

siendo $E_0$ la producción P50 antes de la degradación, $d_1$ la degradación del primer año y $d_{anual}$ la de cada año siguiente.

# Desarrollo del cálculo

## Modelo de pérdidas del sistema

La energía entregada resulta de aplicar, en cascada, los factores de pérdida desde la irradiación sobre el plano del generador hasta el punto de conexión.

### Transposición al plano del generador

La irradiación anual sobre el plano del generador difiere de la horizontal en **@@MEMO_TRANSPOSITION_GAIN@@ %**, según la inclinación y el acimut adoptados y el modelo de transposición de la memoria de recurso solar.

### Parte I. Ángulo de incidencia y obstáculos

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@INC_TILT@@° / @@INC_AZIMUTH@@° (Norte hacia el Este) |
| Coeficiente $b_0$ | @@INC_B0@@ |
| Pérdida por ángulo de incidencia | @@INC_INCIDENCE_LOSS@@ % |

@@INC_OBSTACLES@@

### Parte II. Sombras entre filas

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@ROW_TILT@@° / @@ROW_AZIMUTH@@° (Norte hacia el Este) |
| Filas | @@ROW_ROWS@@ |
| Paso entre filas | @@ROW_PITCH@@ m |
| Fondo proyectado de una fila | @@ROW_DEPTH@@ m |
| Longitud inclinada de una fila | @@ROW_SLOPE@@ m |

@@ROW_TABLE_MONTHS@@

@@ROW_RESULT_SENTENCE@@

![Pérdida mensual por sombra entre filas](./assets/row_shading_loss.png){ width=75% }

::: {custom-style="Anexo"}
Figura 3. Pérdida mensual por sombra entre filas.
:::

El cálculo es geométrico. No incluye el efecto eléctrico de la sombra parcial, la radiación difusa que ocultan las filas, el terreno en pendiente ni obstáculos del entorno.

### Parte III. Pérdidas del sistema y Performance Ratio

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

### Incertidumbre y escenarios probabilísticos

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

# Resultados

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
- ASHRAE. Modelo del modificador del ángulo de incidencia.
- Memorias FV-MC-01, FV-MC-01 y FV-MC-02 de este proyecto.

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

![Recurso solar mensual y temperatura ambiente](./assets/monthly_resource.png)

![Rendimientos de referencia y final y Performance Ratio mensual](./assets/performance_indicators.png)

### Pérdidas

![Pérdida mensual por sombra entre filas](./assets/row_shading_loss.png)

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
