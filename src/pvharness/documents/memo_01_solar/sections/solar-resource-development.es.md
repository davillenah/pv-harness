## Geometría solar y movimiento aparente del Sol

La geometría solar constituye la base física sobre la cual se desarrolla todo el análisis energético del recurso solar.

La Tierra no mantiene una posición constante respecto al Sol durante el año. Como consecuencia de su movimiento de traslación y de la inclinación de su eje de rotación, la posición aparente del Sol varía continuamente, modificando la duración de los días, la altura solar y la cantidad de energía disponible sobre la superficie terrestre.

Este fenómeno es el responsable de las estaciones del año y explica las variaciones estacionales observadas en la disponibilidad del recurso solar.

La correcta caracterización de estos fenómenos permite estimar con precisión la energía disponible para aplicaciones fotovoltaicas.

### Días medios representativos

La evaluación mensual del recurso solar no requiere el análisis individual de todos los días del año.

Para representar adecuadamente el comportamiento medio de cada mes se utilizan los días medios representativos propuestos por Klein (1977), los cuales permiten reproducir con precisión suficiente las condiciones promedio de cada período mensual.

La aplicación de este criterio conduce a la selección de un día representativo para cada mes calendario, expresado tanto como fecha convencional como mediante su correspondiente número juliano.

Los valores adoptados para el presente estudio se presentan a continuación.

| **Concepto** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Día medio** | @@ROW_MEAN_DAY@@ |
| **$n$** | @@ROW_DAY_NUMBER@@ |

Los valores anteriores representan los días julianos equivalentes utilizados para todos los cálculos astronómicos posteriores.

### Declinación solar

La declinación solar representa el desplazamiento angular aparente del Sol respecto al plano ecuatorial terrestre.

Este parámetro describe la posición relativa de la Tierra respecto al Sol durante el año y constituye una de las variables fundamentales para el cálculo de la geometría solar.

Se calcula mediante la expresión propuesta por Cooper (1969):

$$ \delta = 23,45 \cdot \sin \left(360 \cdot \frac{284+n}{365}\right) \quad [^\circ] $$

Donde:

- **$\delta$:** declinación solar.
- **$n$:** día juliano correspondiente al día medio del mes.

### Ángulo horario de puesta del Sol

El ángulo horario de puesta del Sol representa el desplazamiento angular existente entre el mediodía solar y el instante de ocaso.

A partir de este parámetro es posible determinar la duración efectiva del día y la energía extraterrestre disponible.

$$ \omega_{s} = \arccos ( -\tan\phi \cdot \tan\delta ) \quad [^\circ] $$

Donde:

- **$\omega_{s}$:** ángulo horario de puesta del Sol.
- **$\phi$:** latitud geográfica.
- **$\delta$:** declinación solar.

### Duración teórica del día

Una vez determinado el ángulo horario de puesta del Sol, puede obtenerse la duración máxima teórica de cada día.

$$ N = \frac{2}{15} \omega_{s} \quad [\text{horas}] $$

Donde:

- **$N$:** duración máxima teórica del día.
- **$\omega_{s}$:** ángulo horario de puesta del Sol.
- **15:** velocidad angular aparente de rotación terrestre expresada en grados por hora.

La duración teórica del día constituye un parámetro fundamental para la estimación de la energía solar disponible a lo largo del año.

### Trayectoria solar en fechas críticas

La altura del Sol al mediodía solar es $\alpha_s = 90^\circ - |\phi - \delta|$, con $\phi$ la latitud y $\delta$ la declinación del día. La salida y la puesta del Sol surgen del ángulo horario $\omega_s$, corregido por la diferencia entre la longitud del sitio y la del meridiano estándar y por la ecuación del tiempo (Spencer, 1971). Los solsticios y los equinoccios fijan los extremos de la trayectoria a lo largo del año.

@@CRITICAL_DATES_TABLE@@

### Carta solar

La trayectoria aparente del Sol se representa en la carta solar de la Figura @@FIG_SUN_PATH@@: para el día medio de cada mes, la altura solar $\alpha_s = \arcsin(\cos\theta_z)$ en función del acimut medido desde el Norte geográfico, con las líneas de igual hora solar $(\omega = 15^\circ\,(h - 12))$. La línea discontinua indica el acimut del plano adoptado.

![](./assets/sun_path_chart.png){ width=85% }

::: {custom-style="Anexo"}
Figura @@FIG_SUN_PATH@@. Carta solar del emplazamiento: trayectoria del Sol en el día medio de cada mes y líneas de hora solar.
:::

## Irradiación extraterrestre

La energía solar emitida por el Sol experimenta diversas pérdidas antes de alcanzar la superficie terrestre.

Para comprender la magnitud de dichas pérdidas resulta necesario estimar inicialmente la energía disponible fuera de la atmósfera.

Esta energía se denomina irradiación extraterrestre y representa el máximo recurso energético teóricamente disponible.

La irradiación extraterrestre media diaria se obtiene mediante:

$$ \bar{H}_{o} = \frac{24 \cdot G_{sc}}{\pi} \left( 1 + 0,033\cos \frac{360n}{365} \right) \cdot \left( \cos \delta \cos \phi \sin \omega_{s} + \frac{\pi \omega_{s}}{180} \sin \delta \sin \phi \right) \quad \left[ \frac{kWh}{m^{2}\cdot \text{día}} \right]
$$

Donde:

- **$\bar{H}_{o}$:** irradiación extraterrestre media diaria.
- **$G_{sc}$:** constante solar.
- **$n$:** día juliano.
- **$\delta$:** declinación solar.
- **$\phi$:** latitud geográfica.
- **$\omega_s$:** ángulo horario de puesta del Sol.

Este parámetro constituye el límite superior teórico del recurso energético disponible para cada período analizado.

## Caracterización atmosférica

La atmósfera terrestre modifica significativamente la radiación procedente del Sol.

Durante su recorrido hacia la superficie terrestre, la radiación solar experimenta fenómenos de absorción, reflexión, dispersión y difusión.

Como consecuencia de dichos fenómenos, la energía disponible sobre el terreno resulta siempre inferior a la energía disponible fuera de la atmósfera.

La caracterización de estas pérdidas se realiza mediante el índice de claridad atmosférico.

### Índice de claridad atmosférico

El índice de claridad atmosférico relaciona la energía medida sobre la superficie terrestre con la energía disponible fuera de la atmósfera.

$$ \bar{K}_{T} = \frac{\bar{H}}{\bar{H}_{o}} $$

Donde:

- **$\bar{K}_{T}$:** índice de claridad atmosférico.
- **$\bar{H}$:** irradiación global horizontal.
- **$\bar{H}_{o}$:** irradiación extraterrestre.

Este indicador permite cuantificar de forma indirecta la transparencia media de la atmósfera para cada período mensual.

Valores elevados de $\bar{K}_{T}$ indican atmósferas relativamente transparentes, mientras que valores reducidos reflejan mayores pérdidas atmosféricas.

## Descomposición de la radiación solar

La radiación solar global que alcanza la superficie horizontal $(\bar{H})$ se compone de dos fracciones físicas diferenciadas: la **radiación directa** $(\bar{H}_b)$, que incide en línea recta desde el disco solar sin haber sufrido desviaciones, y la **radiación difusa** $(\bar{H}_d)$, correspondiente a la energía dispersada por moléculas atmosféricas, aerosoles y nubosidad antes de alcanzar el suelo.

Esta separación resulta indispensable para la etapa posterior de transposición al plano inclinado, dado que cada componente responde a una ley geométrica distinta respecto de la inclinación $(\beta)$ y el acimut $(A)$ del generador.

### Fracción difusa

La proporción mensual de radiación difusa respecto de la global horizontal $(\bar{K}_d = \bar{H}_d / \bar{H})$ se estima mediante la correlación de Collares-Pereira y Rabl $(1979)$:

$$ \bar{K}_{d} = 0,775 + 0,00606(\omega_{s}-90) - [0,505 + 0,00455(\omega_{s}-90)] \cos(115\bar{K}_{T}-103) $$

Donde:

* **$\bar{K}_{d}$:** fracción difusa media mensual (adimensional).
* **$\omega_{s}$:** ángulo horario de puesta del Sol para el día promedio del mes, en grados $(^\circ)$. El argumento de la función coseno debe evaluarse también en grados sexagesimales.
* **$\bar{K}_{T}$:** índice de claridad atmosférico medio mensual $(\bar{H} / \bar{H}_0$, adimensional).

### Componentes difusa y directa horizontal

Una vez determinada la fracción difusa, la irradiación difusa horizontal media diaria $(\bar{H}_d)$ y la componente directa horizontal $(\bar{H}_b)$ se obtienen respectivamente mediante:

$$ \bar{H}_{d} = \bar{K}_{d} \cdot \bar{H} $$

Donde:

* **$\bar{H}$:** irradiación global horizontal media diaria mensual, expresada en $\text{kWh/m}^2\cdot\text{día}$.
* **$\bar{H}_{d}$:** irradiación difusa horizontal media diaria mensual, expresada en $\text{kWh/m}^2\cdot\text{día}$.
* **$\bar{H}_{b}$:** irradiación directa horizontal media diaria mensual, expresada en $\text{kWh/m}^2\cdot\text{día}$.


## Transposición al plano de captación

Los datos climáticos disponibles en atlas solares y bases meteorológicas se presentan habitualmente para superficies horizontales.

Por este motivo, resulta necesario transformar las componentes radiativas horizontales hacia el plano inclinado real de captación.

### Factor geométrico de radiación directa

La corrección de la componente directa se realiza mediante el factor geométrico de transposición:

$$ \bar{R}_{b} = \frac{ \cos\phi_\beta\cos\delta\sin\omega'_{s} + \left(\frac{\pi}{180}\right)\omega'_{s}\sin\phi_\beta\sin\delta }{
\cos\phi\cos\delta\sin\omega_{s} + \left(\frac{\pi}{180}\right)\omega_{s}\sin\phi\sin\delta } $$

Siendo:

$$ \omega'_{s} = \min \left[ \arccos(-\tan\phi\tan\delta); \arccos(-\tan\phi_\beta\tan\delta) \right] $$

Donde:

- **$\bar{R}_{b}$:** factor geométrico medio mensual.
- **$\phi$:** latitud geográfica.
- **$\beta$:** inclinación del módulo.
- **$\delta$:** declinación solar.
- **$\omega_s$:** ángulo horario horizontal.
- **$\omega'_s$:** ángulo horario del plano inclinado.
- **$\phi_\beta$:** latitud efectiva del plano orientado al ecuador: $\phi - \beta$ si $\phi \ge 0$ y $\phi + \beta$ si $\phi < 0$.

El factor anterior permite corregir la componente directa de la radiación en función de la geometría real del campo fotovoltaico.

#### Plano con cualquier acimut

La expresión cerrada anterior es válida únicamente para planos orientados al ecuador. El plano del proyecto presenta un acimut de $@@AZIMUTH@@^\circ$ y el método debe valer para cualquier orientación.

Por este motivo, para la configuración adoptada el factor $\bar{R}_b$ se determina por integración horaria a lo largo del día medio de cada mes:

$$
\bar{R}_{b} =
\frac{\int_{-\omega_s}^{\omega_s} I_{b}\,\dfrac{\max(0,\cos\theta)}{\cos\theta_{z}}\,dt}
{\int_{-\omega_s}^{\omega_s} I_{b}\,dt}
$$

Siendo:

$$
\cos\theta =
\sin\beta\,(\cos A\,n_{N} + \sin A\,n_{E})
+
\cos\beta\,\cos\theta_{z}
$$

Donde:

- **$\bar{R}_{b}$:** factor geométrico medio mensual.
- **$I_b$:** irradiancia directa horizontal horaria.
- **$\omega$:** ángulo horario solar.
- **$n_N$:** componente horizontal Norte del vector solar, $n_{N} = \sin\delta\cos\phi - \cos\delta\sin\phi\cos\omega$.
- **$n_E$:** componente horizontal Este del vector solar, $n_{E} = -\cos\delta\sin\omega$.
- **$\cos\theta_z$:** cosseno del ángulo cenital solar, $\sin\phi\sin\delta + \cos\phi\cos\delta\cos\omega$.
- **$\theta_z$:** ángulo cenital solar.
- **$\theta$:** ángulo de incidencia solar sobre el plano de captación.

La irradiancia directa horizontal horaria se obtiene a partir de la distribución horaria de las irradiaciones global y difusa diarias:

$$ I_{b}(\omega) = \bar{H}\,r_{t}(\omega) - \bar{H}_{d}\,r_{d}(\omega) \quad [kWh/m^2\cdot h] $$
 
$$ r_{d} = \frac{\pi}{24}\,\frac{\cos\omega - \cos\omega_s}{\sin\omega_s - \dfrac{\pi\,\omega_s}{180}\cos\omega_s}, \qquad r_{t} = r_{d}\,(a + b\cos\omega) $$
 
$$ a = 0,409 + 0,5016\sin(\omega_s - 60^\circ), \qquad b = 0,6609 - 0,4767\sin(\omega_s - 60^\circ) $$

Donde:

- **$r_d$:** factor de distribución horaria de la irradiación difusa (Liu y Jordan, 1963).
- **$r_t$:** factor de distribución horaria de la irradiación global (Collares-Pereira y Rabl, 1979).
- **$a$, $b$:** coeficientes de la correlación de Collares-Pereira y Rabl.
- **$\bar{H}_d$:** irradiación difusa horizontal media diaria.
- **$\bar{H}$:** irradiación global horizontal media diaria.

La integración del factor $\bar{R}_b$ se realiza entre la salida y la puesta del Sol $(-\omega_s \le \omega \le \omega_s)$ mediante una suma discreta de @@INTEGRATION_POINTS@@ puntos equiespaciados, utilizando un paso temporal:

$$ dt = \frac{d\omega}{15} \quad [\text{h}] $$

donde $\omega$ corresponde al ángulo horario expresado en hora solar.

La componente directa únicamente se computa cuando el Sol se encuentra por encima del horizonte $(\cos\theta_z > @@MIN_COS_ZENITH@@)$ y el plano recibe irradiación por su cara frontal $(\cos\theta > 0)$. Fuera de dichas condiciones la contribución se considera nula.

Este procedimiento evita singularidades numéricas en las proximidades del horizonte y garantiza que solo se contabilice la radiación efectivamente incidente sobre la superficie de captación.

<!-- La expresión cerrada se conserva como referencia para la orientación hacia el ecuador y como verificación interna del procedimiento horario (apartado «Verificación de los resultados»). -->

### Irradiación total sobre el plano inclinado

La irradiación disponible sobre el plano de captación fotovoltaico se obtiene mediante la suma de tres contribuciones energéticas independientes:

- componente directa transpuesta al plano inclinado;
- componente difusa procedente del hemisferio celeste;
- componente reflejada por el terreno circundante.

La irradiación total sobre el plano inclinado se calcula mediante el modelo isotrópico de Liu y Jordan (1963):

$$ \bar{H}_{T} = \bar{H}_{b}\bar{R}_{b} + \bar{H}_{d} \left( \frac{1+\cos\beta}{2} \right) + \bar{H} \rho \left( \frac{1-\cos\beta}{2}
\right) \left[ \frac{kWh}{m^2\cdot \text{día}} \right]$$

Donde:

- **$\bar{H}_{T}$:** irradiación total sobre el plano inclinado.
- **$\bar{H}_{b}$:** irradiación directa horizontal media diaria.
- **$\bar{R}_{b}$:** factor geométrico de transposición.
- **$\bar{H}_{d}$:** irradiación difusa horizontal media diaria.
- **$\beta$:** inclinación del módulo fotovoltaico.
- **$\bar{H}$:** irradiación global horizontal media diaria.

### Irradiación directa normal

La irradiación directa normal media diaria $(\bar{H}_{bn})$ se obtiene de la misma distribución horaria, dividiendo la irradiancia directa horizontal por el coseno del ángulo cenital en cada hora con el Sol sobre el horizonte:

$$ \bar{H}_{bn} = \sum_{\omega=-\omega_s}^{\omega_s} \frac{I_b(\omega)}{\cos\theta_z(\omega)}\,\frac{d\omega}{15} \quad [kWh/m^2\cdot día] $$

Donde:

- **$\bar{H}_{bn}$:** irradiación directa normal media diaria (DNI diaria).
- **$I_b$:** irradiancia directa horizontal horaria.
- **$\cos\theta_z$:** coseno del ángulo cenital; las horas con $\cos\theta_z$ menor que el mínimo declarado no se integran.
- **$\rho$:** albedo del terreno.

La ecuación anterior integra simultáneamente los efectos de la orientación, inclinación y reflexión del terreno sobre la irradiación incidente en el plano de captación.

El modelo isotrópico supone que la irradiación difusa se distribuye de manera uniforme sobre el hemisferio celeste, por lo que no representa explícitamente el brillo circunsolar ni el brillo del horizonte.

### Factor global de transposición

El factor global de transposición permite cuantificar la ganancia o pérdida energética asociada a la instalación de los módulos fotovoltaicos con una determinada inclinación respecto de una superficie horizontal.

Este coeficiente compara directamente la energía disponible sobre el plano de captación con la energía disponible sobre una superficie horizontal ubicada en el mismo emplazamiento.

$$ \bar{R} = \frac{\bar{H}_{T}}{\bar{H}} $$

Donde:

- **$\bar{R}$:** factor global de transposición medio mensual.
- **$\bar{H}_{T}$:** irradiación total incidente sobre el plano inclinado.
- **$\bar{H}$:** irradiación global horizontal media diaria.

Valores superiores a la unidad indican una ganancia energética respecto de la superficie horizontal, mientras que valores inferiores a la unidad indican una reducción de la energía captada.

## Análisis de orientación e inclinación

Con el fin de verificar el desempeño geométrico de la implantación proyectada $(\beta = @@TILT@@^\circ;\ A = @@AZIMUTH@@^\circ)$, se contrasta la irradiación media anual incidente sobre el plano adoptado frente al máximo teórico alcanzable en el emplazamiento. El porcentaje de aprovechamiento relativo $(P)$ se define como:

$$ P = \frac{ \bar{H}_{T} }{ \bar{H}_{T,\text{opt}} } \cdot 100 \quad [\%] $$

Donde:

* **$P$:** aprovechamiento relativo de la configuración adoptada, en porcentaje $[\%]$.
* **$\bar{H}_{T}$:** irradiación global media anual en el plano inclinado adoptado, en $\text{kWh/m}^2\cdot\text{día}$.
* **$\bar{H}_{T,\text{opt}}$:** irradiación global media anual máxima teórica para la ubicación, en $\text{kWh/m}^2\cdot\text{día}$.

Para identificar el punto óptimo y visualizar la sensibilidad del recurso frente a variaciones de orientación e inclinación, se realizó un barrido paramétrico completo $(@@SWEEP_TILT_MIN@@^\circ \le \beta \le @@SWEEP_TILT_MAX@@^\circ;\ @@SWEEP_AZ_MIN@@^\circ \le A < @@SWEEP_AZ_MAX@@^\circ)$ utilizando el mismo modelo de transposición. Los resultados se representan en el disco de irradiación de la Figura @@FIG_DISC@@.

![](./assets/irradiation_disc.png){ width=65% }

::: {custom-style="Anexo"}
Figura @@FIG_DISC@@. Disco de irradiación calculado con los datos de la presente memoria. La estrella indica la configuración adoptada.
:::

El barrido paramétrico arroja un óptimo anual de $\bar{H}_{T,\text{opt}} = @@POA_OPTIMUM@@\text{ kWh/m}^2\cdot\text{día}$ para $\beta \approx @@TILT_OPTIMUM@@^\circ$ y $A = @@AZIMUTH_OPTIMUM@@^\circ$. La configuración adoptada alcanza $\bar{H}_T = @@POA_DAILY@@\text{ kWh/m}^2\cdot\text{día}$, lo que representa un aprovechamiento relativo de:

$$ P = \frac{@@POA_DAILY@@}{@@POA_OPTIMUM@@} \cdot 100 = @@UTILIZATION_PCT@@\;\% $$

@@CLAUSE_TILT_REASON@@

### Sensibilidad a la inclinación y al acimut

Con el objetivo de cuantificar el efecto de la inclinación sobre el recurso disponible, se evaluó la irradiación anual incidente en el plano de captación para distintos valores de $(\beta)$, manteniendo constante el acimut adoptado para el proyecto.

Los resultados obtenidos permiten visualizar la sensibilidad energética asociada a la inclinación del generador fotovoltaico.

| **$\beta$ $[^\circ]$** | @@ROW_TILT_SENS_HEADER@@ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_TILT_SENS_POA@@ |
| **Relativo al máximo $[\%]$** | @@ROW_TILT_SENS_RELATIVE@@ |

De manera análoga, se analizó la influencia de la orientación del plano de captación sobre la irradiación anual disponible.

Para ello se mantuvo constante la inclinación adoptada y se evaluó la respuesta del modelo ante distintas desviaciones respecto del Norte geográfico.

Los resultados se resumen a continuación.

| **$A$ $[^\circ]$** | @@ROW_AZIMUTH_SENS_HEADER@@ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_AZIMUTH_SENS_POA@@ |
| **Relativo a $A = @@AZIMUTH_EQUATOR@@^\circ$ $[\%]$** | @@ROW_AZIMUTH_SENS_RELATIVE@@ |

Los resultados muestran la influencia de la orientación sobre el recurso disponible: el acimut del proyecto $(A = @@AZIMUTH@@^\circ)$ @@AZIMUTH_EFFECT@@ respecto de la orientación hacia el ecuador $(A = @@AZIMUTH_EQUATOR@@^\circ)$.

En relación con la inclinación, la irradiación anual se mantiene dentro del $@@PLATEAU_TOLERANCE_PCT@@\;\%$ del máximo entre $\beta = @@PLATEAU_TILT_MIN@@^\circ$ y $\beta = @@PLATEAU_TILT_MAX@@^\circ$.

@@CLAUSE_TILT_CHOICE@@

Por último, el análisis de sensibilidad muestra que una variación del albedo entre $\rho = @@ALBEDO_SENS_MIN@@$ y $\rho = @@ALBEDO_SENS_MAX@@$ modifica la irradiación anual sobre el plano de captación en aproximadamente $@@ALBEDO_EFFECT_PCT@@\;\%$.

<!--
### Verificación y contraste de resultados

Con el objeto de validar tanto el algoritmo de cálculo como la representatividad de la base meteorológica adoptada, se efectuaron dos verificaciones independientes:

#### 1. Consistencia interna del algoritmo de transposición
Para el caso particular de orientación hacia el ecuador $(A = @@AZIMUTH_EQUATOR@@^\circ)$, la integración horaria utilizada para planos con acimut no nulo reproduce la formulación analítica cerrada de Liu y Jordan con una desviación media anual de apenas $@@CLOSED_FORM_DEVIATION_PCT@@\;\%$ en $\bar{H}_T$, confirmando la consistencia matemática del procedimiento numérico.

#### 2. Sensibilidad frente a fuentes meteorológicas alternativas
Finalmente, se evaluó la irradiación anual sobre el plano de diseño $(\beta = @@TILT@@^\circ,\ A = @@AZIMUTH@@^\circ)$ utilizando distintas bases climáticas disponibles para el emplazamiento y comparando contra el algoritmo de transposición interno de PVGIS:

| **Base meteorológica y método de transposición** | $\bar{H}$ $[\text{kWh/m}^2\cdot\text{día}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{día}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{año}]$ | **Diferencia vs. adoptado $[\%]$** |
| :--- | :---: | :---: | :---: | :---: |
| **@@DATA_SOURCE@@ (modelo propio, adoptado)** | @@ROW_COMPARE_ADOPTED@@ |
| @@DATA_SOURCE@@ (transposición horaria de PVGIS) | @@ROW_COMPARE_PVGIS@@ |
| NASA POWER (modelo propio) | @@ROW_COMPARE_NASA@@ |

@@CLAUSE_SOURCE_COMPARISON@@
-->
