<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto identificar las normas y regulaciones aplicables al sistema fotovoltaico y verificar, requisito por requisito, cómo las cumple el proyecto, con remisión a la memoria de cálculo donde se demuestra cada punto.

Un sistema fotovoltaico conectado @@CONNECTION_CONTEXT@@ debe satisfacer normas técnicas de instalaciones eléctricas, de seguridad de los equipos y de acción del viento, y debe además ajustarse al marco regulatorio del suministro eléctrico y de la seguridad en el trabajo. El cumplimiento de estas exigencias es una condición para la aprobación del proyecto y para su puesta en servicio.

En la presente memoria no se realizan cálculos nuevos: se ordena la información de las demás memorias en una matriz de cumplimiento, en la que cada requisito se clasifica como cumplido, condicionado a una confirmación o pendiente de un trámite o verificación externa.

El resultado final del estudio es la matriz de cumplimiento, la lista de pendientes y las verificaciones previas a la puesta en servicio.

# Datos de diseño

El proyecto que se verifica se resume en la siguiente tabla.

| **Parámetro** | **Valor** |
|---|---|
| Ubicación | @@LOCATION@@ |
| Potencia del generador | @@GENERATOR@@ |
| Potencia de inversores | @@INVERTERS@@ |
| Régimen | @@REGIME@@ |
| Esquema de puesta a tierra | @@EARTHING@@ |
| Almacenamiento | @@STORAGE@@ |

# Metodología general de cálculo

La verificación normativa consiste en comparar cada requisito aplicable con la solución adoptada en el proyecto y con la memoria que la demuestra.

## Objetivo de la metodología

La metodología clasifica cada requisito en una de tres categorías según su grado de cumplimiento, a fin de identificar con claridad los puntos que quedan abiertos antes de la puesta en servicio.

## Secuencia general

La secuencia de verificación adoptada es la siguiente:

![Secuencia de verificación del cumplimiento normativo y regulatorio](./assets/regulatory_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de verificación del cumplimiento normativo y regulatorio.
:::

Los estados de cada requisito se resumen en los resultados y se transforman en la lista de pendientes de la memoria consolidada.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| Cumple | Requisito demostrado en una memoria de cálculo | - |
| Condicionado | Cumple si se confirma un dato o documento | - |
| Pendiente | Requiere trámite o verificación externa | - |
| Informativo | No condiciona el diseño | - |

## Modelos y criterios adoptados

@@TABLE_CRITERIA@@

@@REGULATORY_NOTE@@

## Formulación de los cálculos

Para cada norma o regulación se indica su alcance, el requisito aplicable, la forma en que lo cumple el proyecto y su estado: **Cumple** (demostrado en una memoria), **Condicionado** (cumple si se confirma un dato o documento) o **Pendiente** (requiere trámite o verificación externa).

## Alcance de la metodología

La presente memoria verifica el cumplimiento normativo y regulatorio del proyecto.

- los trámites ante la distribuidora;
- las habilitaciones municipales;
- la certificación de los equipos;
- la evaluación económica.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Instalación eléctrica

@@TABLE_ELECTRICAL@@

## Equipos

@@TABLE_EQUIPMENT@@

## Estructura y viento

@@TABLE_STRUCTURE@@

## Marco regulatorio del suministro eléctrico

@@TABLE_REGULATORY@@

## Verificaciones previas a la puesta en servicio

@@VERIFICATIONS@@

# Resultados

@@TABLE_COUNTS@@

![Estado de cumplimiento normativo del proyecto](./assets/compliance_state.png){ width=60% }

::: {custom-style="Anexo"}
Figura 2. Estado de cumplimiento normativo del proyecto.
:::

# Conclusiones

@@CONCLUSION@@

# Referencias

@@REFERENCES@@

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Ubicación | @@INPUT_LOCATION@@ |
| Generador | @@INPUT_GENERATOR@@ |
| Inversores | @@INPUT_INVERTERS@@ |
| Régimen | @@INPUT_REGIME@@ |
| Esquema de puesta a tierra | @@EARTHING@@ |

## Anexo B - Evidencia gráfica

### Estado de cumplimiento

![Estado de cumplimiento normativo del proyecto](./assets/compliance_state.png)

### Diagramas y esquemas de cálculo

![Secuencia de verificación del cumplimiento normativo y regulatorio](./assets/regulatory_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| Cumple | Requisito demostrado en una memoria | - |
| Condicionado | Cumple si se confirma un dato o documento | - |
| Pendiente | Requiere trámite o verificación externa | - |
