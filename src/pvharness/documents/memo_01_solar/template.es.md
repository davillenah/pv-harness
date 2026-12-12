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
2. la fuente de datos meteorológicos adoptada y su contraste con otras bases;
3. las componentes de la irradiación, su transposición al plano del generador y la optimización de la inclinación y del acimut;
4. la implantación del generador, la separación entre filas y el análisis de sombras y obstáculos.

# Normativa, fuentes y documentación gráfica asociada

| **Referencia** | **Aplicación** |
|---|---|
| ISO 9060 | Clasificación de los instrumentos de medición de la radiación solar |
| IEC 61724-1 | Desempeño de sistemas fotovoltaicos: monitoreo e indicadores |
| Base de datos meteorológicos | @@SR_DATA_SOURCE@@ (@@SR_DATA_PERIOD@@) |

# Caracterización geográfica y climática del emplazamiento

El emplazamiento, sus coordenadas, el huso horario y la altitud se detallan en la fuente de datos y bases de diseño del recurso, más abajo en este capítulo.

@@SR_CLIMATE_TEXT@@

@@SR_CLIMATE_TABLE@@

## Temperaturas extremas de diseño

| **Parámetro climático de diseño** | **Símbolo** | **Valor** | **Unidad** | **Uso** |
|---|---|---|---|---|
| Temperatura ambiente mínima de diseño | $T_{amb,min}$ | @@DB_AMBIENT_MIN@@ | °C | Tensión máxima en vacío del string (FV-MC-02) |
| Temperatura ambiente máxima de diseño | $T_{amb,max}$ | @@DB_AMBIENT_MAX@@ | °C | Tensión mínima del string y conductores (FV-MC-02) |
| Temperatura de celda en frío | $T_{cel,min}$ | @@DB_COLD_CELL@@ | °C | Potencia máxima efectiva (FV-MC-03) |
| Modelo térmico del módulo | - | @@DB_THERMAL_MODEL@@ | - | Temperatura de celda en FV-MC-02 y FV-MC-03 |
| Velocidad básica del viento | $V$ | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ | m/s | Acción del viento sobre el generador (FV-MC-04) |

La temperatura máxima de celda se calcula en FV-MC-02 con el modelo térmico del módulo seleccionado.

## Fuente de datos y bases de diseño del recurso

@@SR_DATA@@

# Caracterización mensual del recurso solar

## Metodología de cálculo del recurso solar

@@SR_METHOD@@

@@SR_RESULTS@@

@@EY_RESOURCE@@

# Geometría solar, brújula de acimut y disco de irradiación

@@SR_DEVELOPMENT@@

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

La incertidumbre del recurso solar adoptada es de **@@EY_SIG_IRRADIANCE@@ %**, combinada en FV-MC-03 con las de modelo, pérdidas y variabilidad interanual. El rendimiento de referencia del plano del generador, según IEC 61724-1, es $Y_r$ = **@@EY_MEMO_YR@@ kWh/kWp·año**.

# Cuadro de salidas cerradas hacia FV-MC-02, FV-MC-03 y FV-MC-04

| **Dato de salida cerrado** | **Valor adoptado** | **Documento destino** |
|---|---|---|
| Temperaturas ambiente de diseño ($T_{amb,min}$ / $T_{amb,max}$) | @@DB_AMBIENT_MIN@@ °C / @@DB_AMBIENT_MAX@@ °C | FV-MC-02 |
| Irradiación anual en el plano del generador ($H_{POA}$) | @@SR_POA_ANNUAL@@ kWh/m²·año | FV-MC-03 |
| Pérdida por ángulo de incidencia | @@EY_INC_INCIDENCE_LOSS@@ % | FV-MC-03 |
| Pérdida anual por sombra entre filas | @@EY_ROW_ANNUAL_LOSS@@ % | FV-MC-03 |
| Incertidumbre del recurso solar ($\sigma_{irr}$) | @@EY_SIG_IRRADIANCE@@ % | FV-MC-03 |
| Geometría de montaje ($\beta$ / $\gamma$ / altitud $z$) | @@SR_TILT@@° / @@SR_AZIMUTH@@° / @@SR_ALTITUDE@@ m | FV-MC-04 |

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
