<!--
Memoria FV-MC-01: evaluación del recurso solar, climatología y geometría solar. Documento escrito con los marcadores
del recurso solar (SR_), de las bases de diseño (DB_), de los planos de las superficies (SP_), de la implantación (AL_)
o de los seguidores (TG_), de los estudios de sombras (SH_, SW_) y de las pérdidas del plano del módulo de producción
(EY_). Una parte que no aplica a la instalación se reemplaza por su texto de ausencia. La plantilla no contiene datos
del proyecto, solo marcadores.
-->

# Objeto y alcance

La presente memoria establece la caracterización solarimétrica, térmica y geométrica del emplazamiento. Constituye la base meteorológica y de implantación física de las etapas siguientes de la ingeniería: el diseño eléctrico (FV-MC-02), la producción energética (FV-MC-03) y el cálculo estructural (FV-MC-04). Comprende:

1. la caracterización geográfica y climática del sitio, con las temperaturas extremas de diseño;
2. la fuente de datos meteorológicos adoptada;
3. las componentes de la irradiación, su transposición al plano del generador y la optimización de la inclinación y del acimut;
4. la implantación del generador, la separación entre filas y el análisis de sombras y obstáculos.

# Normativa y fuentes

| **Referencia** | **Aplicación** |
|---|---|
| Peel, Finlayson y McMahon (2007) | Clasificación climática de Köppen-Geiger |
| Spencer (1971) | Ecuación del tiempo |
| Souka y Safwat (1966), modelo ASHRAE | Modificador del ángulo de incidencia |
| IEC 61724-1 | Desempeño de sistemas fotovoltaicos: monitoreo e indicadores |
| Base de datos meteorológicos | @@SR_CLAUSE_SOURCE_ANNEX@@ |

# Caracterización geográfica y climática del emplazamiento

@@SR_DATA@@

## Clasificación climática

@@SR_CLIMATE_TEXT@@

@@SR_CLIMATE_TABLE@@

## Temperaturas extremas de diseño

| **Parámetro climático de diseño** | **Símbolo** | **Valor** | **Unidad** | **Uso** |
|---|---|---|---|---|
| Temperatura ambiente mínima de diseño | $T_{amb,min}$ | @@DB_AMBIENT_MIN@@ | °C | Tensión máxima en vacío de la serie de módulos (FV-MC-02) |
| Temperatura ambiente máxima de diseño | $T_{amb,max}$ | @@DB_AMBIENT_MAX@@ | °C | Tensión mínima de la serie y conductores (FV-MC-02) |
| Temperatura de celda en frío | $T_{cel,min}$ | @@DB_COLD_CELL@@ | °C | Potencia máxima efectiva (FV-MC-03) |
| Modelo térmico del módulo | - | @@DB_THERMAL_MODEL@@ | - | Temperatura de celda en FV-MC-02 y FV-MC-03 |
| Velocidad básica del viento | $V$ | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ | m/s | Acción del viento sobre el generador (FV-MC-04) |

La temperatura de celda en frío $T_{cel,min}$ es un dato de las bases de diseño: corresponde a la irradiancia pico de @@DB_PEAK_IRRADIANCE@@ W/m² con el aire frío, y por eso es mayor que $T_{amb,min}$, que se da sin irradiancia.

Con el modelo NMOT, la temperatura máxima de celda se obtiene sumando a la ambiente máxima el calentamiento por la irradiancia, medido en el ensayo NMOT del módulo, y la sobreelevación del montaje:

$$ T_{cel,max} = T_{amb,max} + \frac{NMOT - T_{NMOT}}{G_{NMOT}} \cdot G + \Delta T_{mont} $$

Donde:

- $T_{cel,max}$: temperatura máxima de celda, en °C; su valor para el módulo adoptado se calcula en FV-MC-02.
- $NMOT$: temperatura nominal de operación del módulo según su ficha técnica, en °C.
- $T_{NMOT}$ y $G_{NMOT}$: temperatura ambiente (@@DB_NMOT_AMBIENT@@ °C) e irradiancia (@@DB_NMOT_IRRADIANCE@@ W/m²) del ensayo NMOT.
- $G$: irradiancia de diseño, @@DB_IRRADIANCE@@ W/m².
- $\Delta T_{mont}$: sobreelevación de temperatura propia del montaje, @@DB_MOUNTING_RISE@@ °C.

La velocidad básica del viento $V$ es la ráfaga de diseño del reglamento de acción del viento adoptado en FV-MC-04, a la altura y con la recurrencia que ese reglamento define. Para el modelo térmico se emplea aparte la velocidad de viento a la altura de los módulos de @@DB_WIND_SPEED@@ m/s, baja porque el caso desfavorable para la temperatura de celda es el de poco viento.

@@EY_OPEN_WIND@@

# Caracterización mensual del recurso solar

@@EY_RESOURCE@@

## Metodología de cálculo del recurso solar

@@SR_METHOD@@

# Geometría solar y transposición al plano del generador

@@SR_DEVELOPMENT@@

## Resultados mensuales del recurso solar

@@SR_RESULTS@@

## Planos de las superficies

@@SP_METHOD@@

@@SP_DEVELOPMENT@@

@@SP_RESULTS@@

# Implantación del generador y separación entre filas

@@AL_METHOD@@

@@AL_DEVELOPMENT@@

@@AL_RESULTS@@

@@TG_METHOD@@

@@TG_DEVELOPMENT@@

@@TG_RESULTS@@

# Análisis de horizonte y sombras cercanas

@@SH_METHOD@@

@@SH_DEVELOPMENT@@

@@SH_RESULTS@@

@@SW_METHOD@@

@@SW_DEVELOPMENT@@

@@EY_PLANE@@

# Incertidumbre solarimétrica y rendimiento base

La incertidumbre típica del recurso solar, $\sigma_{irr}$, es un dato declarado del proyecto: **@@EY_SIG_IRRADIANCE@@ %**. Esta memoria no la desglosa en la de la fuente de datos y la variabilidad interanual; en FV-MC-03 se combina en cuadratura con las incertidumbres del modelo, de las pérdidas y de la variabilidad interanual de la producción.

El rendimiento de referencia del plano del generador, según IEC 61724-1, es el cociente entre la irradiación sobre el plano y la irradiancia de referencia:

$$ Y_r = \frac{H_{POA}}{G_{STC}} $$

Donde:

- $Y_r$: rendimiento de referencia, en kWh/kWp·año, que vale **@@EY_MEMO_YR@@ kWh/kWp·año**.
- $H_{POA}$: irradiación anual sobre el plano del generador, en kWh/m²·año.
- $G_{STC}$: irradiancia de referencia de las condiciones estándar de ensayo, 1 kW/m².

# Cuadro de salidas cerradas hacia FV-MC-02, FV-MC-03 y FV-MC-04

| **Dato de salida cerrado** | **Valor adoptado** | **Documento destino** |
|---|---|---|
| Temperaturas ambiente de diseño ($T_{amb,min}$ / $T_{amb,max}$) | @@DB_AMBIENT_MIN@@ °C / @@DB_AMBIENT_MAX@@ °C | FV-MC-02 |
| Irradiación anual en el plano del generador ($H_{POA}$) | @@SR_POA_ANNUAL@@ kWh/m²·año | FV-MC-03 |
| Pérdida por ángulo de incidencia | @@EY_INC_INCIDENCE_LOSS@@ % | FV-MC-03 |
| Pérdida anual por sombra entre filas | @@EY_ROW_ANNUAL_LOSS@@ % | FV-MC-03 |
| Incertidumbre del recurso solar ($\sigma_{irr}$) | @@EY_SIG_IRRADIANCE@@ % | FV-MC-03 |
| Geometría de montaje ($\beta$ / $A$ / altitud $z$) | @@SR_TILT@@° / @@SR_AZIMUTH@@° / @@SR_ALTITUDE@@ m | FV-MC-04 |
| Velocidad básica del viento ($V$) | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ m/s | FV-MC-04 |
| Paso entre filas ($p$) | @@AL_ADOPTED_ROW_PITCH@@ m | FV-MC-04 |
| Profundidad proyectada del campo ($B_{proy}$) | @@AL_ADOPTED_PROJECTED_WIDTH@@ m | FV-MC-04 |
| Cantidad de módulos / potencia pico | @@AL_ADOPTED_COUNT@@ / @@AL_ADOPTED_KWP@@ kWp | FV-MC-02 |

# Conclusiones

@@SR_CONCLUSIONS@@

@@AL_CONCLUSIONS@@

@@TG_CONCLUSIONS@@

@@SH_CONCLUSIONS@@

@@SW_CONCLUSIONS@@

# Referencias

@@SR_REFERENCES@@

# Anexos

@@SR_ANNEXES@@
