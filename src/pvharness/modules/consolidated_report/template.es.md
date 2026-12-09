<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

@@INTRODUCTION@@

El proyecto abarca desde la determinación del recurso solar hasta la verificación normativa, pasando por la selección de los módulos, la implantación, el viento y la inclinación, las sombras, la selección de los inversores, el diseño eléctrico y el dimensionamiento final con la producción. Cada una de estas etapas se documenta en una memoria específica, y la presente memoria consolidada permite recorrerlas de forma integrada y conocer sus resultados principales.

@@CRITICAL_SUMMARY@@

## Descripción del proyecto

@@DESCRIPTION@@

## Índice de memorias

| **Memoria** | **Contenido** |
|---|---|
| FV-MC-01 | Estudio del recurso solar |
| FV-MC-00 | Bases de diseño |
| FV-MC-02 | Ajuste físico de los módulos |
| FV-MC-03 | Selección de los módulos |
| FV-MC-03-L | Implantación y layout |
| FV-MC-04 | Viento e inclinación |
| FV-MC-05 | Sombras y pérdidas geométricas |
| FV-MC-06 | Selección de los inversores |
| FV-MC-07 | Diseño eléctrico de corriente continua |
| FV-MC-08 | Diseño eléctrico de corriente alterna |
| FV-MC-09 | Dimensionamiento final y producción |
| FV-MC-11 | Cumplimiento normativo y regulatorio |

![Secuencia de las memorias de ingeniería que componen el proyecto](./assets/engineering_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de las memorias de ingeniería que componen el proyecto.
:::

# Hipótesis y datos de partida

@@TABLE_HYPOTHESES@@

# Síntesis de los cálculos

## Recurso solar (FV-MC-01)

@@SOLAR@@

## Módulos (FV-MC-03)

@@MODULES@@

## Implantación (FV-MC-03-L)

@@LAYOUT@@

## Viento (FV-MC-04)

@@WIND@@

## Sombras (FV-MC-05)

@@SHADING@@

## Inversores (FV-MC-06)

@@INVERTERS@@

## Diseño de continua (FV-MC-07)

@@DC_DESIGN@@

## Diseño de alterna (FV-MC-08)

@@AC_DESIGN@@

## Producción (FV-MC-09)

@@TABLE_PRODUCTION@@

![Esquema unifilar simplificado del sistema fotovoltaico sin inyección](./assets/general_scheme.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Esquema unifilar simplificado del sistema fotovoltaico sin inyección.
:::

![Presiones netas de diseño por zona del campo, según el cálculo de viento](./assets/zone_pressures.png){ width=70% }

::: {custom-style="Anexo"}
Figura 3. Presiones netas de diseño por zona del campo, según el cálculo de viento.
:::

# Resultados principales

@@TABLE_RESULTS@@

![Indicadores clave del proyecto](./assets/key_indicators.png){ width=100% }

::: {custom-style="Anexo"}
Figura 4. Indicadores clave del proyecto.
:::

![Producción mensual esperada del generador](./assets/monthly_production.png){ width=75% }

::: {custom-style="Anexo"}
Figura 5. Producción mensual esperada del generador.
:::

# Puntos críticos y pendientes

@@PENDING@@

# Conclusiones

@@CONCLUSION@@

# Referencias

- Memorias de cálculo FV-MC-01 a FV-MC-09 y FV-MC-11 de este proyecto.
- CIRSOC 102-25. *Reglamento argentino de acción del viento sobre las construcciones*.
- AEA 90364-7-712. *Sistemas de suministro de energía mediante paneles solares fotovoltaicos*.
- IEC 61215, IEC 61730, IEC 62109, IEC 62116, IEC 62548.

# Anexos

## Anexo A - Información de entrada

@@TABLE_INPUT@@

## Anexo B - Evidencia gráfica

### Esquemas del proyecto

![Esquema unifilar simplificado del sistema fotovoltaico sin inyección](./assets/general_scheme.png)

![Secuencia de las memorias de ingeniería que componen el proyecto](./assets/engineering_sequence.png)

### Resultados

![Indicadores clave del proyecto](./assets/key_indicators.png)

![Producción mensual esperada del generador](./assets/monthly_production.png)

![Presiones netas de diseño por zona del campo, según el cálculo de viento](./assets/zone_pressures.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| FV-MC-01 | Estudio del recurso solar | - |
| FV-MC-00 | Bases de diseño | - |
| FV-MC-02 | Ajuste físico de los módulos | - |
| FV-MC-03 | Selección de los módulos | - |
| FV-MC-03-L | Implantación y layout | - |
| FV-MC-04 | Viento e inclinación | - |
| FV-MC-05 | Sombras y pérdidas geométricas | - |
| FV-MC-06 | Selección de los inversores | - |
| FV-MC-07 | Diseño eléctrico de corriente continua | - |
| FV-MC-08 | Diseño eléctrico de corriente alterna | - |
| FV-MC-09 | Dimensionamiento final y producción | - |
| FV-MC-11 | Cumplimiento normativo y regulatorio | - |
