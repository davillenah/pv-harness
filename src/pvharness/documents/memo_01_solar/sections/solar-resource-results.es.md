Una vez completadas todas las etapas del procedimiento de cálculo, resulta posible integrar en una única presentación los parámetros astronómicos, meteorológicos y energéticos obtenidos para cada mes del año.

La tabla siguiente resume las principales variables intervinientes y los resultados finales empleados para determinar la irradiación disponible sobre el plano de captación adoptado.

| **Parámetro** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** | **Prom. Anual** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$n$** | @@ROW_DAY_NUMBER_SUMMARY@@ |
| **$\delta$ $[^\circ]$** | @@ROW_DECLINATION@@ |
| **$\omega_{s}$ $[^\circ]$** | @@ROW_SUNSET_ANGLE@@ |
| **$N$ $[\text{h}]$** | @@ROW_DAY_LENGTH@@ |
| **$\bar{H}_{o}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_EXTRATERRESTRIAL@@ |
| **$\bar{H}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_GHI@@ |
| **$\bar{K}_{T}$** | @@ROW_CLEARNESS_INDEX@@ |
| **$\bar{H}_{d}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_DIFFUSE_HORIZONTAL@@ |
| **$\bar{H}_{b}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_BEAM_HORIZONTAL@@ |
| **$\bar{H}_{bn}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_BEAM_NORMAL@@ |
| **$\bar{R}$** | @@ROW_TRANSPOSITION_FACTOR@@ |
| **$\bar{R}_{b}$** | @@ROW_BEAM_FACTOR@@ |
| **$\bar{H}_{T}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA@@ |

Los resultados muestran el comportamiento estacional del recurso solar para la latitud analizada, con el máximo de la irradiación sobre el plano del generador en @@PEAK_MONTH@@ y el mínimo en @@CRITICAL_MONTH@@.

El factor de transposición anual de la inclinación adoptada es $@@TRANSPOSITION_FACTOR_ANNUAL@@$ respecto de una superficie horizontal.

Los promedios anuales de las magnitudes diarias se ponderan por la cantidad de días calendario de cada mes $(d_m)$. Por su parte, el factor geométrico $\bar{R}_b$ corresponde al valor efectivo obtenido mediante integración horaria (apartado *Plano con cualquier acimut*), cuyo promedio anual se pondera por la irradiación directa horizontal mensual:

$$ \bar{R}_{b,\text{anual}} = \frac{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}\,\bar{R}_{b,m}}{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}} $$

La evolución estacional de la irradiación global horizontal $(\bar{H})$ frente a la irradiación efectiva incidente sobre el plano inclinado $(\bar{H}_T)$ se presenta en la Figura @@FIG_MONTHLY@@.

![](./assets/monthly_irradiation.png){ width=80% }

::: {custom-style="Anexo"}
Figura @@FIG_MONTHLY@@. Irradiación horizontal y sobre el plano de captación por mes.
:::

La irradiación total incidente sobre el plano de captación no proviene de un único mecanismo físico, sino de la contribución simultánea de las componentes directa, difusa y reflejada.

El análisis individual de cada una de estas contribuciones permite identificar el origen energético predominante del recurso disponible y comprender el efecto de la geometría adoptada sobre el resultado final.

A continuación se presenta el desglose de dichas componentes para cada mes del año.

| **Componente en plano inclinado** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** | **Prom. Anual** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Directa $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA_BEAM@@ |
| **Difusa $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA_DIFFUSE@@ |
| **Reflejada $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA_REFLECTED@@ |
| **Total $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA@@ |

La componente directa representa aproximadamente el @@BEAM_SHARE_PCT@@ % de la irradiación total anual sobre el plano de captación.

La componente difusa y la reflejada por el terreno aportan en conjunto cerca del @@DIFFUSE_SHARE_PCT@@ %, con el albedo adoptado.

## Indicadores principales del recurso solar

Aunque las tablas anteriores contienen el detalle completo del cálculo, para fines de ingeniería resulta conveniente sintetizar la información más relevante mediante un conjunto reducido de indicadores representativos.

Los parámetros que se presentan a continuación resumen las características principales del recurso solar disponible en el emplazamiento analizado y constituyen los valores de referencia para las memorias posteriores del proyecto.

| **Indicador** | **Valor** |
|-----------|-----------|
| **Irradiación horizontal anual** | @@GHI_ANNUAL@@ kWh/m²·año (@@GHI_DAILY@@ kWh/m²·día) |
| **Irradiación sobre plano inclinado** | @@POA_ANNUAL@@ kWh/m²·año (@@POA_DAILY@@ kWh/m²·día) |
| **Ganancia por inclinación** | +@@TILT_GAIN_PCT@@ % respecto del plano horizontal (factor de transposición medio anual $\bar{R}=@@TRANSPOSITION_FACTOR_ANNUAL@@)$ |
| **HSP promedio** | @@POA_DAILY@@ h/día (1 HSP = 1 kWh/m²) |
| **Mes crítico** | @@CRITICAL_MONTH_CAP@@ |
| **Recurso mes crítico** | @@CRITICAL_POA_DAILY@@ kWh/m²·día (@@CRITICAL_POA_MONTH@@ kWh/m²·mes) |
| **Mes de máximo recurso** | @@PEAK_MONTH_CAP@@ |
| **Recurso máximo** | @@PEAK_POA_DAILY@@ kWh/m²·día (@@PEAK_POA_MONTH@@ kWh/m²·mes) |

Los indicadores anteriores permiten caracterizar el potencial solar del emplazamiento y constituyen parámetros fundamentales para los estudios energéticos posteriores.
