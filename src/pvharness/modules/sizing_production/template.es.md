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

La producción esperada de un sistema fotovoltaico no es un valor único: depende de la irradiación del año, de la temperatura, de las pérdidas del sistema y del envejecimiento de los módulos. Por este motivo, además del valor central (P50), se determinan valores de producción con mayores probabilidades de ser superados, que resultan relevantes para el análisis de riesgo.

@@CLAUSE_CONTEXT@@

El resultado final del estudio es la producción anual y mensual, los valores de P50 a P99, la evolución de la producción a @@YEARS@@ años y la energía aprovechada según distintos escenarios de uso.

# Datos de diseño

Los datos de partida provienen de las memorias de recurso solar, implantación, sombras, inversores y diseño eléctrico de continua y de alterna, y se complementan con las hipótesis de incertidumbre y degradación.

| **Parámetro** | **Valor** |
|---|---|
| Potencia del generador | @@KWP@@ kWp (@@N@@ módulos de @@PMAX@@ Wp) |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Irradiación anual en el plano del generador | @@ANNUAL_PLANE@@ kWh/m² |
| Potencia nominal de alterna | @@AC_KW@@ kW (@@INVERTERS@@) |
| Relación DC/AC | @@RATIO@@ |
| Degradación del módulo (hipótesis de diseño) | @@DEGRADATION_FIRST@@ % el primer año y @@DEGRADATION_ANNUAL@@ % anual a partir del segundo |

# Metodología general de cálculo

La evaluación de la producción integra el recurso solar, el rendimiento del sistema y las incertidumbres propias de cada etapa del cálculo.

## Objetivo de la metodología

La metodología determina la producción esperada y su incertidumbre, proyecta la degradación en el tiempo y estima la energía realmente aprovechada frente a un consumo variable.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo del producción de energía](./assets/production_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo del producción de energía.
:::

Cada etapa utiliza resultados anteriores: la producción mensual alimenta el análisis de incertidumbre y de degradación, y el perfil de uso de la carga determina la fracción aprovechable.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $E$ | Energía producida | kWh |
| $P_{pico}$ | Potencia pico del generador | kWp |
| $H_T$ | Irradiación en el plano del generador | kWh/m² |
| PR | Performance Ratio | - |
| $\sigma$ | Incertidumbre combinada | % |
| $z$ | Factor de la probabilidad de excedencia | - |
| $D$ | Degradación anual | %/año |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| IEC 61724-1 | Evaluación de rendimiento de sistemas fotovoltaicos |
| Combinación cuadrática de incertidumbres | Valores P50, P75, P90 y P99 |
| Degradación lineal | Producción a @@YEARS@@ años |
| Perfil diario senoidal | Energía aprovechada según el uso de la carga |

Los valores de incertidumbre y de degradación son hipótesis de diseño y deben contrastarse con datos medidos y con la garantía del fabricante.

## Formulación de los cálculos

### Pérdidas y Performance Ratio

La energía mensual se calcula con la irradiación en el plano del generador de FV-MC-01 y un Performance Ratio mensual que combina las pérdidas térmicas, calculadas mes a mes, con las pérdidas restantes:

$$ E_m = P_{pico} \cdot \bar H_{T,m} \cdot d_m \cdot PR_m \qquad PR_m = (1 - L_{t,m}) \prod_i (1 - L_i) $$

La pérdida térmica se obtiene con la temperatura de celda $T_c = T_{amb} + @@DAY_RISE@@ + \frac{NOCT - 20}{800} \cdot G_{op}$ y el coeficiente de potencia de −@@GAMMA@@ %/°C, con NOCT = @@NOCT@@ °C.

Las pérdidas por sombras y por ángulo de incidencia provienen @@CLAUSE_LOSS_SOURCE_INCIDENCE@@@@CLAUSE_LOSS_SOURCE_ROWS@@; las de conductores de continua y de alterna, de FV-MC-07 y FV-MC-08; el rendimiento y el recorte por límite de potencia, de FV-MC-06. Las pérdidas por suciedad y desajuste son criterios de proyecto.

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

## Alcance de la metodología

La presente memoria evalúa la producción de energía del generador y su aprovechamiento. No comprende:

- la evaluación económica;
@@CLAUSE_STORAGE@@
- las simulaciones horarias de detalle;
- la determinación del recurso solar.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Pérdidas del sistema

@@TABLE_LOSSES@@

@@TABLE_PR@@

![Cascada de pérdidas que determina el Performance Ratio anual](./assets/pr_losses.png){ width=75% }

::: {custom-style="Anexo"}
Figura 2. Cascada de pérdidas que determina el Performance Ratio anual.
:::

## Potencia máxima efectiva

En condiciones frías y despejadas (celda a @@COLD_CELL@@ °C y @@PEAK_IRRADIANCE@@ W/m²) el generador entrega hasta @@PEAK_DC_KW@@ kW en continua; con el rendimiento del inversor y las pérdidas de alterna, la potencia efectiva en alterna es de **@@EFFECTIVE_KW@@ kW**, frente a los @@AC_KW@@ kW nominales de los inversores. Con una irradiancia instantánea @@BOOST_PCT@@ % mayor (reflexión de nubes) la potencia efectiva sería de @@EFFECTIVE_BOOST_KW@@ kW, @@BOOST_COMMENT@@

## Producción mensual esperada (P50)

@@TABLE_PRODUCTION@@

El generador entrega entre @@WORST_DAY_KWH@@ kWh/día (@@WORST_MONTH@@) y @@BEST_DAY_KWH@@ kWh/día (@@BEST_MONTH@@).@@CURTAILMENT@@

Esta producción resulta del modelo mensual de Performance Ratio con cada pérdida listada antes. La energía anual del informe de selección de inversores (FV-MC-06) proviene de perfiles horarios del día medio con un único factor de continua, solo para comparar configuraciones de inversores: ambas cifras tienen bases distintas y no se espera que coincidan.

![Producción mensual esperada del generador (P50)](./assets/monthly_production.png){ width=80% }

::: {custom-style="Anexo"}
Figura 3. Producción mensual esperada del generador (P50).
:::

## Incertidumbre

@@TABLE_EXCEEDANCE@@

## Degradación a @@YEARS@@ años

@@TABLE_DEGRADATION@@

@@DEGRADATION_NOTE@@

La energía acumulada a @@YEARS@@ años es de @@ACCUMULATED_KWH@@ kWh, con un promedio de @@AVERAGE_KWH@@ kWh/año.

![Evolución de la producción anual por degradación de los módulos](./assets/degradation.png){ width=75% }

::: {custom-style="Anexo"}
Figura 4. Evolución de la producción anual por degradación de los módulos.
:::

## Sensibilidad al Performance Ratio

@@TABLE_SENSITIVITY@@

@@CLAUSE_TITLE@@

@@LOAD_COMMENT@@

@@TABLE_WINDOWS@@

@@TABLE_COVERAGE@@

@@CLAUSE_NOTE@@

![Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso](./assets/load_coverage.png){ width=75% }

::: {custom-style="Anexo"}
Figura 5. Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso.
:::

![Energía aprovechada según las horas diarias de operación de la carga](./assets/self_use.png){ width=75% }

::: {custom-style="Anexo"}
Figura 6. Energía aprovechada según las horas diarias de operación de la carga.
:::

> **Nota.** El perfil de uso de la carga es desconocido. La curva debe ajustarse cuando se disponga de la curva de carga real; un uso concentrado en el mediodía aprovecha casi toda la energía generada.

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Potencia máxima efectiva en alterna | @@EFFECTIVE_KW@@ kW |
| Performance Ratio real (con recorte) | @@PR@@ |
| Producción anual P50 (antes de la degradación) | @@E0@@ kWh |
| Producción específica | @@YIELD@@ kWh/kWp·año |
| Factor de capacidad (CA, @@AC_KW@@ kW) | @@CAPACITY_FACTOR@@ % |
| Producción anual P90 | @@P90@@ kWh |
| Producción en el año @@YEARS@@ | @@LAST_YEAR_KWH@@ kWh |
| Producción acumulada en @@YEARS@@ años | @@ACCUMULATED_KWH@@ kWh |
| Mes de mayor / menor producción | @@BEST_MONTH_TITLE@@ (@@BEST_MONTH_KWH@@ kWh) / @@WORST_MONTH_TITLE@@ (@@WORST_MONTH_KWH@@ kWh) |

![Producción anual según la probabilidad de excedencia](./assets/exceedance_probabilities.png){ width=70% }

::: {custom-style="Anexo"}
Figura 7. Producción anual según la probabilidad de excedencia.
:::

# Conclusiones

El generador de @@KWP@@ kWp produce @@E0@@ kWh por año antes de la degradación de los módulos (P50), con un Performance Ratio real de @@PR@@ y una producción específica de @@YIELD@@ kWh/kWp·año; el valor de P90 es @@P90@@ kWh. La producción mensual varía entre @@WORST_MONTH_KWH@@ kWh (@@WORST_MONTH@@) y @@BEST_MONTH_KWH@@ kWh (@@BEST_MONTH@@). La energía aprovechada depende del perfil de uso de la carga, que es el dato pendiente para cerrar esta evaluación.

# Referencias

- IEC 61724-1. *Photovoltaic system performance – Monitoring*.
- IEC 61853. *Photovoltaic module performance testing and energy rating*.
- Memorias FV-MC-01, FV-MC-03-L, FV-MC-06, FV-MC-07 y FV-MC-08 de este proyecto@@CLAUSE_REF_INCIDENCE@@@@CLAUSE_REF_ROWS@@.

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

### Producción

![Cascada de pérdidas que determina el Performance Ratio anual](./assets/pr_losses.png)

![Producción mensual esperada del generador (P50)](./assets/monthly_production.png)

![Producción anual según la probabilidad de excedencia](./assets/exceedance_probabilities.png)

### Degradación y aprovechamiento

![Evolución de la producción anual por degradación de los módulos](./assets/degradation.png)

![Energía aprovechada según las horas diarias de operación de la carga](./assets/self_use.png)

![Producción fotovoltaica anual frente a la demanda de la carga según las horas diarias de uso](./assets/load_coverage.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo del producción de energía](./assets/production_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $E$ | Energía producida | kWh |
| $P_{pico}$ | Potencia pico | kWp |
| PR | Performance Ratio | - |
| $\sigma$ | Incertidumbre combinada | % |
| $z$ | Factor de excedencia | - |
| $D$ | Degradación anual | %/año |
