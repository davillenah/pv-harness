<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto determinar la irradiación solar disponible sobre el plano de captación fotovoltaico del proyecto, entendida como la cantidad de energía solar que incide sobre la superficie destinada a la instalación de los módulos.

La energía disponible para generación fotovoltaica no depende únicamente de la presencia del Sol. Su magnitud varía en función de la ubicación geográfica del emplazamiento, la época del año, las condiciones atmosféricas y la geometría del sistema de captación, particularmente la orientación y la inclinación de los módulos fotovoltaicos.

Por este motivo, la información meteorológica disponible debe ser procesada mediante una secuencia de cálculos astronómicos, atmosféricos y geométricos que permitan estimar la energía efectivamente incidente sobre el plano de captación. Este procedimiento transforma los datos climáticos de partida en una magnitud energética representativa de las condiciones reales de funcionamiento del sistema.

El resultado del estudio corresponde a la irradiación total media diaria sobre el plano de captación fotovoltaico, expresada en kilovatios-hora por metro cuadrado por día. Este parámetro constituye la condición de borde energética utilizada posteriormente para el dimensionamiento del sistema y para la estimación de la producción eléctrica desarrollada en las memorias posteriores del proyecto.

# Datos de diseño

La determinación de la irradiación disponible sobre el plano de captación requiere definir previamente las condiciones geográficas, geométricas y ambientales del proyecto.

La ubicación del emplazamiento establece las condiciones astronómicas que gobiernan la trayectoria aparente del Sol a lo largo del año, mientras que la orientación y la inclinación de los módulos determinan la fracción de radiación que finalmente incide sobre la superficie de captación.

Los parámetros presentados en este apartado constituyen los datos de entrada adoptados para todos los cálculos desarrollados en la presente memoria.

## Emplazamiento

La instalación objeto de análisis corresponde a:

* **Cliente:** @@CLIENT@@
* **Sitio / Planta:** @@SITE@@
* **Localidad:** @@LOCALITY@@
* **Provincia / Estado:** @@PROVINCE@@
* **País:** @@COUNTRY@@

El emplazamiento se encuentra localizado en una región con condiciones aptas para el aprovechamiento del recurso solar mediante sistemas fotovoltaicos.

@@SITE_FIGURE@@

La ubicación general del proyecto permite contextualizar el entorno geográfico considerado en los análisis desarrollados en los apartados siguientes.

## Ubicación geográfica

La ubicación geográfica del emplazamiento define el sistema de referencia utilizado para los cálculos astronómicos y energéticos desarrollados en esta memoria. A partir de estas coordenadas se determinan parámetros fundamentales como la declinación solar, la duración del día, los ángulos horarios y la irradiación extraterrestre.

Los parámetros adoptados para el emplazamiento son los siguientes:

* **Latitud $(\phi)$:** $@@LATITUDE@@^\circ (\text{@@LATITUDE_DMS@@})$
* **Longitud $(L_{loc})$:** $@@LONGITUDE@@^\circ \text{ } (\text{@@LONGITUDE_DMS@@})$
* **Meridiano estándar $(L_{ref})$:** $@@STANDARD_MERIDIAN@@^\circ \text{ } (\text{@@TIME_ZONE@@})$
* **Altitud sobre el nivel del mar:** $\approx @@ALTITUDE@@\;m$

Estos parámetros permanecen constantes durante todo el desarrollo del cálculo y constituyen la base geométrica del modelo adoptado.

## Configuración del campo fotovoltaico

Además de las condiciones geográficas del emplazamiento, la irradiación captada depende de la geometría del plano receptor y de las características del entorno inmediato.

Para el cálculo de la irradiación sobre el plano inclinado se adoptan los siguientes parámetros de diseño:

- **Inclinación del plano $(\beta)$:** $@@TILT@@^\circ \text{ } (\text{adoptada por criterio estructural / viento})$
- **Acimut del plano $(A)$:** $@@AZIMUTH@@^\circ @@AZIMUTH_CARDINAL@@ (\gamma \text{=} @@AZIMUTH_DUFFIE@@^\circ \text{en convención Duffie–Beckman})$
- **Albedo del terreno $(\rho)$:** $@@ALBEDO@@ \text{ } (\text{superficie estándar de suelo natural / pavimento})$

@@CLAUSE_MOUNT_HEIGHT@@

La orientación adoptada define la dirección de observación del plano de captación respecto del Norte geográfico y condiciona la cantidad de radiación directa interceptada a lo largo del año.

La disposición en planta del campo fotovoltaico y la referencia angular utilizada en esta memoria se ilustran en la siguiente figura.

![](./assets/azimuth_plane.png){ width=65% }

::: {custom-style="Anexo"}
Figura @@FIG_AZIMUTH@@. Acimut del plano de captación respecto del Norte geográfico $(A = @@AZIMUTH@@^\circ)$.
:::

@@CLAUSE_AZIMUTH_BASIS@@

@@CLAUSE_AZIMUTH_SCOPE@@

## Parámetros físicos

La constante solar representa el flujo energético medio procedente del Sol medido fuera de la atmósfera terrestre y constituye uno de los parámetros fundamentales de los modelos de cálculo empleados en la presente memoria.

- **Constante solar $(G_{sc})$:** $@@SOLAR_CONSTANT_W@@\;W/m^2$ $(@@SOLAR_CONSTANT_KW@@\;kW/m^2)$

Se adopta el valor de $@@SOLAR_CONSTANT_W@@\;W/m^2$ (Duffie y Beckman, 2013), en concordancia con las correlaciones y modelos utilizados en los cálculos posteriores. En las ecuaciones energéticas se emplea la expresión equivalente $G_{sc} = @@SOLAR_CONSTANT_KW@@\;kW/m^2$, lo que permite obtener directamente los resultados en $\text{kWh/m}^2\cdot\text{día}$.

Este parámetro interviene exclusivamente en la determinación de la irradiación extraterrestre, que constituye la referencia física para la caracterización atmosférica posterior.

## Fuente de información meteorológica

@@CLAUSE_SOURCE_ORIGIN@@

La caracterización energética del emplazamiento requiere disponer de información representativa del recurso solar disponible a largo plazo. Para ello se adopta una base meteorológica que proporciona valores medios mensuales de irradiación global horizontal obtenidos a partir de registros históricos y modelos climáticos validados.

La herramienta entrega la irradiación acumulada mensual en $\text{kWh/m}^2\cdot\text{mes}$; el valor medio diario de cada mes se obtiene dividiendo dicho acumulado por la cantidad de días calendario correspondientes (considerando @@FEBRUARY_DAYS@@ días para febrero).

@@CLAUSE_SOURCE_BASIS@@

@@CLAUSE_SOURCE_PROCESSING@@

Los valores resultantes constituyen la condición meteorológica de partida para todos los cálculos posteriores de caracterización atmosférica y transposición al plano inclinado.

La distribución mensual adoptada para la presente memoria se presenta a continuación.

| **Mes** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** | **Prom. anual** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}$ [$\text{kWh/m}^2\cdot\text{día}$]** | @@ROW_GHI_SOURCE@@ |

*Nota: El promedio anual ($@@GHI_DAILY@@\text{ kWh/m}^2\cdot\text{día}$) corresponde a la media ponderada por la cantidad de días de cada mes ($@@GHI_ANNUAL_PRECISE@@\text{ kWh/m}^2\cdot\text{año}$).*

<!--
La irradiación horizontal de @@DATA_SOURCE@@ supera en @@GHI_DIFF_ANNEX_PCT@@ % a la del Anexo I (@@GHI_DAILY@@ frente a @@GHI_ANNEX@@ kWh/m²·día) y es @@GHI_DIFF_NASA_PCT@@ % inferior a la de NASA POWER (@@GHI_NASA@@ kWh/m²·día). Las implicancias sobre la incertidumbre del recurso se analizan en el apartado «Verificación de los resultados».
-->

# Metodología general de cálculo

La irradiación disponible sobre el plano de captación no puede obtenerse directamente a partir de los datos meteorológicos de entrada.

La determinación del recurso requiere integrar sucesivamente modelos astronómicos, atmosféricos y geométricos que permitan transformar la irradiación global horizontal suministrada por la fuente climática en irradiación efectiva sobre el plano real de los módulos fotovoltaicos.

El procedimiento adoptado reproduce la secuencia física seguida por la radiación solar desde su ingreso a la atmósfera terrestre hasta su incidencia sobre la superficie de captación.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![](./assets/solar_sequence.png)

::: {custom-style="Anexo"}
Figura @@FIG_SEQUENCE@@. Diagrama de secuencia para la determinación de la irradiación en el plano de captación.
:::

La secuencia anterior muestra la relación existente entre las principales variables del modelo y el orden en que cada una interviene durante el cálculo.

A partir de los datos geográficos y meteorológicos iniciales se determinan progresivamente los parámetros astronómicos, la caracterización atmosférica y los factores de transposición necesarios para obtener la irradiación total sobre el plano de captación fotovoltaico.

## Variables empleadas

Los apartados siguientes utilizan variables astronómicas, meteorológicas y geométricas ampliamente empleadas en ingeniería solar.

Con el fin de facilitar la lectura de las ecuaciones y la interpretación de los resultados, se resumen a continuación los símbolos utilizados, su significado físico y las unidades correspondientes.

| **Símbolo** | **Descripción** | **Unidad** |
|----------|----------|----------|
| $\phi$ | Latitud geográfica | ° |
| $\beta$ | Inclinación de los módulos | ° |
| $A$ | Acimut del plano (desde el Norte hacia el Este) | ° |
| $\gamma$ | Acimut en convención Duffie–Beckman $(\gamma = A - 180^\circ$, cero hacia el sur, este negativo y oeste positivo$)$ | ° |
| $n$ | Día medio mensual | - |
| $\delta$ | Declinación solar | ° |
| $\omega_{s}$ | Ángulo horario de puesta del sol | ° |
| $N$ | Duración teórica del día | h |
| $\bar{H}_{o}$ | Irradiación extraterrestre | kWh/m²·día |
| $\bar{H}$ | Irradiación horizontal global | kWh/m²·día |
| $\bar{K}_{T}$ | Índice de claridad atmosférico | - |
| $\bar{K}_{d}$ | Fracción difusa | - |
| $\bar{H}_{d}$ | Irradiación difusa | kWh/m²·día |
| $\bar{H}_{b}$ | Irradiación directa | kWh/m²·día |
| $\bar{R}_{b}$ | Factor geométrico | - |
| $\omega$ | Ángulo horario solar | ° |
| $\theta$ | Ángulo de incidencia solar sobre el plano | ° |
| $\theta_z$ | Ángulo cenital solar | ° |
| $r_t$ | Factor de distribución horaria de la irradiación global | 1/h |
| $r_d$ | Factor de distribución horaria de la irradiación difusa | 1/h |
| $I_b$ | Irradiancia directa horizontal horaria | kWh/m²·h |
| $n_N$, $n_E$ | Componentes horizontales (Norte y Este) del vector solar | - |
| $G_{sc}$ | Constante solar | kW/m² |
| $\bar R$ | Factor global de transposición | - |
| $\bar{H}_{T}$ | Irradiación sobre plano inclinado | kWh/m²·día |

La nomenclatura anterior se mantiene de forma consistente a lo largo de toda la memoria con el objeto de facilitar la trazabilidad entre ecuaciones, tablas y resultados.

## Modelos matemáticos adoptados

La determinación de la irradiación sobre el plano de captación combina modelos astronómicos, meteorológicos y geométricos ampliamente aceptados en la literatura especializada.

Cada formulación cumple una función específica dentro de la secuencia de cálculo y se emplea exclusivamente en la etapa para la cual fue desarrollada y validada.

| **Modelo** | **Aplicación en la presente memoria** |
|-----------|-----------|
| **Klein (1977)** | Determinación de los días medios representativos de cada mes. |
| **Cooper (1969)** | Cálculo de la declinación solar. |
| **@@CLAUSE_MODEL_SOURCE_LABEL@@** | Obtención de la irradiación global horizontal media mensual. |
| **Collares-Pereira y Rabl (1979)** | Determinación de la fracción difusa y de la distribución horaria de la irradiación global. |
| **Liu y Jordan (1963)** | Descomposición difusa y modelo isotrópico de transposición al plano inclinado. |
| **Integración horaria propia** | Determinación del factor geométrico de transposición para acimuts distintos de cero. |

Los modelos anteriores constituyen metodologías de referencia en ingeniería solar y permiten desarrollar una evaluación coherente del recurso energético disponible sobre el plano de captación fotovoltaico.

# Desarrollo del cálculo

## Geometría solar y movimiento aparente del Sol

La geometría solar constituye la base física de todos los cálculos desarrollados en la presente memoria.

La posición aparente del Sol respecto de un punto determinado de la superficie terrestre varía continuamente como consecuencia de la combinación entre la rotación de la Tierra sobre su eje y su movimiento de traslación alrededor del Sol. Estos fenómenos modifican la altura solar, la duración del día y la energía disponible en cada época del año.

La correcta descripción de estas variaciones permite cuantificar las condiciones de irradiación que posteriormente serán utilizadas en la caracterización atmosférica y en la transposición hacia el plano de captación fotovoltaico.

### Días medios representativos

La evaluación mensual del recurso solar se realiza mediante días medios representativos, evitando la necesidad de calcular individualmente cada uno de los días del año.

Para ello se adoptan los días medios propuestos por Klein (1977), los cuales permiten representar adecuadamente las condiciones promedio de cada mes mediante un único día equivalente.

Los valores empleados en la presente memoria se presentan a continuación.

| **Concepto** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Día medio** | @@ROW_MEAN_DAY@@ |
| **$n$** | @@ROW_DAY_NUMBER@@ |

Los valores anteriores corresponden a los días julianos representativos utilizados en todos los cálculos astronómicos desarrollados en los apartados siguientes.

### Declinación solar

La declinación solar representa la posición angular aparente del Sol respecto del plano ecuatorial terrestre.

Este parámetro describe la variación estacional de la geometría Sol-Tierra y constituye una de las variables fundamentales para la determinación de la trayectoria solar.

Se calcula mediante la expresión propuesta por Cooper (1969):

$$ \delta = 23,45 \cdot \sin \left(360 \cdot \frac{284+n}{365}\right) \quad [^\circ] $$

Donde:

- **$\delta$:** declinación solar.
- **$n$:** día juliano correspondiente al día medio del mes.

### Ángulo horario de puesta del Sol

La duración del período diurno depende del instante en que el Sol cruza el horizonte al final de cada día.

Dicha condición se expresa mediante el ángulo horario de puesta del Sol, definido como el desplazamiento angular existente entre el mediodía solar y el instante de ocaso.

Su valor se obtiene mediante:

$$ \omega_{s} = \arccos ( -\tan\phi \cdot \tan\delta ) \quad [^\circ] $$

Donde:

- **$\omega_{s}$:** ángulo horario de puesta del Sol.
- **$\phi$:** latitud geográfica.
- **$\delta$:** declinación solar.

Este parámetro interviene posteriormente en el cálculo de la duración del día y de la irradiación extraterrestre.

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

$$ \bar{R}_{b} = \frac{ \cos(\phi + \beta)\cos\delta\sin\omega'_{s} + \left(\frac{\pi}{180}\right)\omega'_{s}\sin(\phi+\beta)\sin\delta }{
\cos\phi\cos\delta\sin\omega_{s} + \left(\frac{\pi}{180}\right)\omega_{s}\sin\phi\sin\delta } $$

Siendo:

$$ \omega'_{s} = \min \left[ \arccos(-\tan\phi\tan\delta); \arccos(-\tan(\phi+\beta)\tan\delta) \right] $$

Donde:

- **$\bar{R}_{b}$:** factor geométrico medio mensual.
- **$\phi$:** latitud geográfica.
- **$\beta$:** inclinación del módulo.
- **$\delta$:** declinación solar.
- **$\omega_s$:** ángulo horario horizontal.
- **$\omega'_s$:** ángulo horario del plano inclinado.

El factor anterior permite corregir la componente directa de la radiación en función de la geometría real del campo fotovoltaico.

#### Plano con acimut distinto de cero

La expresión cerrada anterior es válida únicamente para planos orientados al ecuador (en el hemisferio sur, al Norte; $A = 0^\circ)$. Dado que el plano del proyecto presenta un acimut de $@@AZIMUTH@@^\circ$, la aplicación directa de dicha expresión sobreestimaría la componente directa captada.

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

<!-- La expresión cerrada se conserva como referencia para la condición $A = 0^\circ$ y como verificación interna del procedimiento horario (apartado «Verificación de los resultados»). -->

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

El barrido paramétrico arroja un óptimo anual de $\bar{H}_{T,\text{opt}} = @@POA_OPTIMUM@@\text{ kWh/m}^2\cdot\text{día}$ para $\beta \approx @@TILT_OPTIMUM@@^\circ$ y $A = @@AZIMUTH_OPTIMUM@@^\circ$ (orientación Norte pura). La configuración adoptada alcanza $\bar{H}_T = @@POA_DAILY@@\text{ kWh/m}^2\cdot\text{día}$, lo que representa un aprovechamiento relativo de:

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
| **Relativo a $A = 0^\circ$ $[\%]$** | @@ROW_AZIMUTH_SENS_RELATIVE@@ |

Los resultados obtenidos muestran que la orientación adoptada presenta una influencia reducida sobre el recurso disponible. Para el caso analizado, el acimut del proyecto $(A = @@AZIMUTH@@^\circ)$ produce una disminución de apenas $@@AZIMUTH_LOSS_PCT@@\;\%$ respecto de la orientación Norte pura $(A = 0^\circ)$.

En relación con la inclinación, la irradiación anual presenta una meseta amplia entre $@@PLATEAU_TILT_MIN@@^\circ$ y $@@PLATEAU_TILT_MAX@@^\circ$, dentro de la cual las variaciones de captación resultan inferiores al $@@PLATEAU_TOLERANCE_PCT@@\;\%$. Esto indica que el rendimiento energético es poco sensible a modificaciones moderadas del ángulo de inclinación.

@@CLAUSE_TILT_CHOICE@@

Por último, el análisis de sensibilidad muestra que una variación del albedo entre $\rho = @@ALBEDO_SENS_MIN@@$ y $\rho = @@ALBEDO_SENS_MAX@@$ modifica la irradiación anual sobre el plano de captación en aproximadamente $@@ALBEDO_EFFECT_PCT@@\;\%$, por lo que la influencia de este parámetro resulta despreciable para el presente estudio.

<!--
### Verificación y contraste de resultados

Con el objeto de validar tanto el algoritmo de cálculo como la representatividad de la base meteorológica adoptada, se efectuaron tres verificaciones independientes:

#### 1. Consistencia interna del algoritmo de transposición
Para el caso particular de orientación Norte pura $(A = 0^\circ)$, la integración horaria utilizada para planos con acimut no nulo reproduce la formulación analítica cerrada de Liu y Jordan con una desviación media anual de apenas $@@CLOSED_FORM_DEVIATION_PCT@@\;\%$ en $\bar{H}_T$, confirmando la consistencia matemática del procedimiento numérico.

#### 2. Contraste del factor de transposición $(\bar{R})$ con el Anexo II de la SSERyEE
Se compararon los factores mensuales de transposición $(\bar{R} = \bar{H}_T / \bar{H})$ obtenidos con el modelo de esta memoria frente a las tablas de referencia del *Anexo II de la Guía del Recurso Solar* (SSERyEE, estación @@REF_STATION@@, latitud $@@REF_STATION_LATITUDE@@$) para una superficie con $\beta = @@REF_TILT@@^\circ$ y $A = @@REF_AZIMUTH@@^\circ$:

| **Fuente del factor $\bar{R}$ $(\beta = @@REF_TILT@@^\circ,\ A = @@REF_AZIMUTH@@^\circ)$** | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Sep | Oct | Nov | Dic | **Prom.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Anexo II SSERyEE** | @@ROW_REF_R_ANNEX@@ |
| **Presente memoria** | @@ROW_REF_R_MODEL@@ |

Los valores mensuales presentan una concordancia estrecha, con una diferencia máxima puntual de $@@REF_R_MAX_DIFF@@$ y coincidencia exacta en el promedio aritmético anual $(@@REF_R_MODEL_MEAN@@)$.

#### 3. Sensibilidad frente a fuentes meteorológicas alternativas
Finalmente, se evaluó la irradiación anual sobre el plano de diseño $(\beta = @@TILT@@^\circ,\ A = @@AZIMUTH@@^\circ)$ utilizando distintas bases climáticas disponibles para el emplazamiento y comparando contra el algoritmo de transposición interno de PVGIS:

| **Base meteorológica y método de transposición** | $\bar{H}$ $[\text{kWh/m}^2\cdot\text{día}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{día}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{año}]$ | **Diferencia vs. adoptado $[\%]$** |
| :--- | :---: | :---: | :---: | :---: |
| **@@DATA_SOURCE@@ (modelo propio, adoptado)** | @@ROW_COMPARE_ADOPTED@@ |
| @@DATA_SOURCE@@ (transposición horaria de PVGIS) | @@ROW_COMPARE_PVGIS@@ |
| NASA POWER (modelo propio) | @@ROW_COMPARE_NASA@@ |
| Anexo I SSERyEE (modelo propio) | @@ROW_COMPARE_ANNEX@@ |

@@CLAUSE_SOURCE_COMPARISON@@
-->

# Resultados

Una vez completadas todas las etapas del procedimiento de cálculo, resulta posible integrar en una única presentación los parámetros astronómicos, meteorológicos y energéticos obtenidos para cada mes del año.

La tabla siguiente resume las principales variables intervinientes y los resultados finales empleados para determinar la irradiación disponible sobre el plano de captación adoptado.

| **Parámetro** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** | **Prom. Anual** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$n$** | @@ROW_DAY_NUMBER_SUMMARY@@ |
| **$\delta$ $[^\circ]$** | @@ROW_DECLINATION@@ |
| **$\omega_{s}$ $[^\circ]$** | @@ROW_SUNSET_ANGLE@@ |
| **$N$ $[\text{h}]$** | @@ROW_DAY_LENGTH@@ |
| **$\bar{H}_{0}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_EXTRATERRESTRIAL@@ |
| **$\bar{H}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_GHI@@ |
| **$\bar{K}_{T}$** | @@ROW_CLEARNESS_INDEX@@ |
| **$\bar{H}_{d}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_DIFFUSE_HORIZONTAL@@ |
| **$\bar{H}_{b}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_BEAM_HORIZONTAL@@ |
| **$\bar{H}_{bn}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_BEAM_NORMAL@@ |
| **$\bar{R}$** | @@ROW_TRANSPOSITION_FACTOR@@ |
| **$\bar{R}_{b}$** | @@ROW_BEAM_FACTOR@@ |
| **$\bar{H}_{T}$ $[\text{kWh/m}^2\cdot\text{día}]$** | @@ROW_POA@@ |

Los resultados evidencian el comportamiento estacional característico del recurso solar para la latitud analizada, con máximos durante el período estival y mínimos durante los meses de invierno.

Asimismo, se observa que la inclinación adoptada permite mantener un factor de transposición anual superior a la unidad, incrementando la energía captada respecto de una superficie horizontal.

Los promedios anuales de las magnitudes diarias se ponderan por la cantidad de días calendario de cada mes $(d_m)$. Por su parte, el factor geométrico $\bar{R}_b$ corresponde al valor efectivo obtenido mediante integración horaria (apartado *Plano con acimut distinto de cero*), cuyo promedio anual se pondera por la irradiación directa horizontal mensual:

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

Se observa que la componente directa constituye la principal contribución al recurso energético disponible durante la mayor parte del año, representando aproximadamente el @@BEAM_SHARE_PCT@@ % de la irradiación total anual sobre el plano de captación.

La componente difusa aporta cerca del @@DIFFUSE_SHARE_PCT@@ %, mientras que la contribución reflejada por el terreno resulta prácticamente despreciable para los valores de albedo adoptados.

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

# Conclusiones

Para la configuración adoptada $(\beta = @@TILT@@^\circ$, $A = @@AZIMUTH@@^\circ)$, el emplazamiento presenta una irradiación media sobre el plano de captación de **@@POA_DAILY@@ kWh/m²·día** (@@POA_ANNUAL@@ kWh/m²·año), equivalente a @@POA_DAILY@@ HSP promedio. La orientación e inclinación seleccionadas aprovechan el **@@UTILIZATION_PCT@@ %** del recurso disponible en la configuración óptima teórica para la región (β = @@TILT_OPTIMUM@@°, A = @@AZIMUTH_OPTIMUM@@°), con una ganancia de **+@@TILT_GAIN_PCT@@ %** respecto de un plano horizontal. Si se compara únicamente con el mismo acimut adoptado (A = @@AZIMUTH@@°), el máximo anual es de @@POA_MAX_AT_AZIMUTH@@ kWh/m²·día (β = @@TILT_MAX_AT_AZIMUTH@@°), y la inclinación de @@TILT@@° aprovecha el @@UTILIZATION_AT_AZIMUTH_PCT@@ % de ese máximo.

El mes crítico es @@CRITICAL_MONTH@@ (**@@CRITICAL_POA_DAILY@@ kWh/m²·día**) y el de máximo recurso es @@PEAK_MONTH@@ (**@@PEAK_POA_DAILY@@ kWh/m²·día**).

Los valores obtenidos corresponden a la irradiación incidente sobre el plano de captación bajo las hipótesis adoptadas; no constituyen producción eléctrica, la cual se determina en la memoria FV-MC-03.

Hipótesis de diseño adoptadas: inclinación $\beta = @@TILT@@^\circ$ (criterio de viento); albedo $\rho = @@ALBEDO@@$; acimut $A = @@AZIMUTH@@^\circ$ medido desde el Norte hacia el Este; valores de $\bar H$ de @@DATA_SOURCE@@ (promedio @@DATA_PERIOD@@).

Los resultados obtenidos confirman que la geometría adoptada resulta técnicamente adecuada para el proyecto y constituyen la base de cálculo para la memoria de implantación y layout FV-MC-01 y para las memorias posteriores de ingeniería.

En consecuencia, el emplazamiento dispone de un recurso solar adecuado para aplicaciones fotovoltaicas de generación distribuida, presentando una disponibilidad energética estable durante todo el año y un comportamiento consistente con las condiciones climáticas características de la región.

La irradiación determinada en la presente memoria constituye la condición de borde energética utilizada para el dimensionamiento del sistema fotovoltaico y para la estimación de la producción eléctrica desarrollada en las memorias posteriores del proyecto.

# Referencias

- Collares-Pereira, M., y Rabl, A. (1979). *The Average Distribution of Solar Radiation*.

- Cooper, P. I. (1969). *The Absorption of Radiation in Solar Stills*.

- Duffie, J. A., y Beckman, W. A. (2013). *Solar Engineering of Thermal Processes*.

@@CLAUSE_LOCAL_REFERENCE@@

- Klein, S. A. (1977). *Calculation of Monthly Average Insolation on Tilted Surfaces*.

- Liu, B. Y. H., y Jordan, R. C. (1963). *The Long-Term Average Performance of Flat-Plate Solar-Energy Collectors*.

- Subsecretaría de Energías Renovables y Eficiencia Energética. *Guía del Recurso Solar* y sus Anexos I a VI.

- NASA POWER Project. *Prediction Of Worldwide Energy Resources, climatología mensual*.

@@CLAUSE_SOURCE_REFERENCE@@

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Sitio | @@SITE@@ |
| Latitud | @@LATITUDE@@° |
| Longitud | @@LONGITUDE@@° |
| Altitud | @@ALTITUDE@@ m |
| Inclinación del plano | @@TILT@@° |
| Acimut del plano | @@AZIMUTH@@° |
| Albedo | @@ALBEDO@@ |
| Fuente de datos | @@CLAUSE_SOURCE_ANNEX@@ |

## Anexo B - Evidencia gráfica

@@SITE_ANNEX@@### Resultados

![Irradiación mensual](./assets/monthly_irradiation.png)

![Disco de irradiación calculado](./assets/irradiation_disc.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $\bar{H}$ | Irradiación horizontal global | kWh/m²·día |
| $\bar{K}_{T}$ | Índice de claridad atmosférico | - |
| $\bar{H}_{d}$ | Irradiación difusa | kWh/m²·día |
| $\bar{R}$ | Factor global de transposición | - |
| $\bar{H}_{T}$ | Irradiación sobre plano inclinado | kWh/m²·día |
