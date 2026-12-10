La ubicación geográfica del proyecto constituye el punto de partida de todo el análisis.

La posición del emplazamiento sobre la superficie terrestre determina la trayectoria aparente del Sol a lo largo del año y, en consecuencia, la cantidad de energía disponible para una instalación fotovoltaica.

Asimismo, la orientación y la inclinación de los módulos influyen directamente sobre la cantidad de radiación que finalmente puede ser captada y convertida en energía eléctrica.

Para el desarrollo de la presente memoria de cálculo se adoptan los parámetros de diseño y ubicación indicados a continuación.

## Emplazamiento

La instalación objeto de análisis corresponde a:

* **Cliente:** @@CLIENT@@
* **Sitio / Planta:** @@SITE@@
* **Localidad:** @@LOCALITY@@
* **Provincia / Estado:** @@PROVINCE@@
* **País:** @@COUNTRY@@

El emplazamiento se encuentra localizado en una región con condiciones climáticas aptas para aplicaciones fotovoltaicas.

@@SITE_FIGURE@@

## Ubicación geográfica

La ubicación geográfica constituye el conjunto de coordenadas de referencia utilizado para todos los cálculos astronómicos y energéticos desarrollados en la presente memoria. A continuación, se detallan los parámetros del emplazamiento:

* **Latitud $(\phi)$:** $@@LATITUDE@@^\circ (\text{@@LATITUDE_DMS@@})$
* **Longitud $(L_{loc})$:** $@@LONGITUDE@@^\circ \text{ } (\text{@@LONGITUDE_DMS@@})$
* **Meridiano estándar $(L_{ref})$:** $@@STANDARD_MERIDIAN@@^\circ \text{ } (\text{@@TIME_ZONE@@})$
* **Altitud sobre el nivel del mar:** $\approx @@ALTITUDE@@\;m$

## Configuración del campo fotovoltaico

Para el cálculo de la irradiación sobre el plano inclinado se adoptan los parámetros geométricos y condiciones de entorno que se detallan a continuación.

Estos valores definen la orientación y la configuración física consideradas en todos los cálculos desarrollados en la presente memoria.

- **Inclinación del plano $(\beta)$:** $@@TILT@@^\circ \text{ } (\text{valor de diseño adoptado})$
- **Acimut del plano $(A)$:** $@@AZIMUTH@@^\circ @@AZIMUTH_CARDINAL@@ (\gamma \text{=} @@AZIMUTH_DUFFIE@@^\circ \text{en convención Duffie–Beckman})$
- **Albedo del terreno $(\rho)$:** $@@ALBEDO@@ \text{ } (\text{valor de diseño adoptado})$
@@CLAUSE_MOUNT_HEIGHT@@

La disposición en planta del campo fotovoltaico y su orientación respecto del Norte geográfico se ilustran en la siguiente Figura.

![](./assets/azimuth_plane.png){ width=65% }

::: {custom-style="Anexo"}
Figura @@FIG_AZIMUTH@@. Acimut del plano de captación respecto del Norte geográfico $(A = @@AZIMUTH@@^\circ)$.
:::

@@CLAUSE_AZIMUTH_BASIS@@

@@CLAUSE_AZIMUTH_SCOPE@@

## Parámetros físicos

La constante solar representa el flujo energético medio procedente del Sol medido fuera de la atmósfera terrestre y constituye uno de los parámetros fundamentales de los modelos de cálculo adoptados.

- **Constante solar $(G_{sc})$:** $@@SOLAR_CONSTANT_W@@\;W/m^2$ $(@@SOLAR_CONSTANT_KW@@\;kW/m^2)$

Se adopta el valor de $@@SOLAR_CONSTANT_W@@\;W/m^2$ (Duffie y Beckman, 2013), coherente con el empleado en la formulación de las correlaciones de Collares-Pereira y Rabl y de Liu y Jordan utilizadas en la presente memoria. En la ecuación de irradiación extraterrestre se emplea en la forma $G_{sc} = @@SOLAR_CONSTANT_KW@@\;kW/m^2$, de modo que el resultado se obtiene directamente en $kWh/m^2\cdot\text{día}$.

## Fuente de información meteorológica

@@CLAUSE_SOURCE_ORIGIN@@

La herramienta entrega la irradiación acumulada mensual en $\text{kWh/m}^2\cdot\text{mes}$; el valor medio diario de cada mes se obtiene dividiendo dicho acumulado por la cantidad de días calendario correspondientes (considerando @@FEBRUARY_DAYS@@ días para febrero).

@@CLAUSE_SOURCE_BASIS@@

@@CLAUSE_SOURCE_PROCESSING@@

Estos valores constituyen la información meteorológica de partida empleada en los cálculos posteriores de caracterización atmosférica y transposición al plano inclinado.

La distribución mensual adoptada para la presente memoria se presenta a continuación.

| **Mes** | **Ene** | **Feb** | **Mar** | **Abr** | **May** | **Jun** | **Jul** | **Ago** | **Sep** | **Oct** | **Nov** | **Dic** | **Prom. anual** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}$ [$\text{kWh/m}^2\cdot\text{día}$]** | @@ROW_GHI_SOURCE@@ |

*Nota: El promedio anual ($@@GHI_DAILY@@\text{ kWh/m}^2\cdot\text{día}$) corresponde a la media ponderada por la cantidad de días de cada mes ($@@GHI_ANNUAL_PRECISE@@\text{ kWh/m}^2\cdot\text{año}$).*
