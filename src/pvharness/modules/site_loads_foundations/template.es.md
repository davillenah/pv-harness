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

El estudio compara los valores declarados en los datos del proyecto con la capacidad del módulo adoptado (@@MODULE@@) y con los resultados de ensayo de los apoyos. Calcula solo lo que permiten los datos declarados: todo lo que falta se lista como asunto abierto y no se supone ningún valor.

# Datos de diseño

## Carga de nieve

| **Parámetro** | **Valor** |
|---|---|
| Carga de nieve de diseño del sitio | @@SNOW_LOAD@@ Pa |
| Fuente de la carga de nieve | @@SNOW_SOURCE@@ |
| Carga de ensayo frontal del módulo adoptado | @@FRONT_TEST@@ Pa |
| Factor de seguridad de cargas de las bases de diseño | @@SAFETY_FACTOR@@ |

## Corrosión

| **Parámetro** | **Valor** |
|---|---|
| Categoría de corrosión del sitio | @@CORROSION_CATEGORY@@ |
| Fuente de la categoría | @@CORROSION_SOURCE@@ |

@@TABLE_MATERIALS@@

## @@CLAUSE_SUPPORT_TESTS@@

| **Parámetro** | **Valor** |
|---|---|
| Tipo de apoyo | @@FOUNDATION_KIND@@ |
| Succión de diseño del conjunto | @@UPLIFT@@ kN |
| Acción horizontal de diseño del conjunto | @@LATERAL@@ kN |
| Fuente de las acciones de diseño | @@ACTIONS_SOURCE@@ |
| Factor aplicado a las acciones de diseño | @@ACTION_FACTOR@@ |

## Drenaje y nivel de inundación

| **Parámetro** | **Valor** |
|---|---|
| Drenaje | @@DRAINAGE@@ |
| Nivel de inundación sobre el suelo | @@FLOOD_LEVEL@@ m |
| Parte activa más baja sobre el suelo | @@LIVE_HEIGHT@@ m |
| Holgura exigida sobre el nivel de inundación | @@FREEBOARD@@ m |

## Frecuencia natural

| **Parámetro** | **Valor** |
|---|---|
| Frecuencia natural más baja de la estructura | @@FREQUENCY@@ Hz |
| Frecuencia por debajo de la cual la estructura es flexible | @@THRESHOLD@@ Hz |
| Parámetro de respuesta dinámica declarado | @@RESPONSE@@ |

# Metodología general de cálculo

Cada verificación compara una demanda declarada con una capacidad declarada y indica lo que falta cuando alguna de las dos no está disponible. El estudio no tiene límite, factor ni umbral propio: cada uno se lee de los datos, con su fuente, o de las bases de diseño.

## Variables utilizadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $q_s$ | Carga de nieve de diseño del sitio | Pa |
| $q_{test}$ | Carga de ensayo frontal del módulo | Pa |
| $\gamma$ | Factor de seguridad de cargas | - |
| $R_{zone}$ | Resultado de ensayo de una zona (tracción o lateral) | kN |
| $F$ | Acción de diseño del conjunto | kN |
| $k$ | Factor aplicado a la acción de diseño | - |
| $n$ | Apoyos instalados | - |
| $f_1$ | Frecuencia natural más baja de la estructura | Hz |
| $f_{lim}$ | Frecuencia por debajo de la cual la estructura es flexible | Hz |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Carga de ensayo declarada dividida por el factor de seguridad de cargas | Capacidad del módulo frente a la nieve |
| Resultado de ensayo frente a la parte afectada de la acción de diseño | Capacidad a tracción y lateral de cada zona |
| Parte activa más baja frente al nivel de inundación más la holgura exigida | Agua del sitio |
| Frecuencia frente al umbral declarado | Estructura rígida o flexible |

## Formulación

$$ q_s \leq \frac{q_{test}}{\gamma} $$

$$ k \, \frac{F}{n} \leq R_{zone} $$

$$ f_1 \geq f_{lim} \Rightarrow \text{estructura rígida} $$

# Desarrollo del cálculo

## Carga de nieve

@@SNOW_STATEMENT@@

## @@CLAUSE_SUPPORT_TESTS@@

@@FOUNDATION_STATEMENT@@

@@TABLE_ZONES@@

## Corrosión

@@CORROSION_STATEMENT@@

## Drenaje y nivel de inundación

@@WATER_STATEMENT@@

## Frecuencia natural

@@DYNAMIC_STATEMENT@@

# Resultados

| **Verificación** | **Resultado** |
|---|---|
| Capacidad del módulo frente a la nieve | @@SNOW_CAPACITY@@ Pa |
| Utilización de esa capacidad por la carga de nieve | @@SNOW_UTILISATION@@ % |
| Parte activa más baja sobre el nivel de inundación | @@CLEARANCE@@ m |

## Asuntos abiertos

@@OPEN_MATTERS@@

# Conclusiones

@@CONCLUSION@@

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Carga de nieve de diseño | @@SNOW_LOAD@@ Pa |
| Categoría de corrosión | @@CORROSION_CATEGORY@@ |
| Succión de diseño | @@UPLIFT@@ kN |
| Acción horizontal de diseño | @@LATERAL@@ kN |
| Nivel de inundación | @@FLOOD_LEVEL@@ m |
| Frecuencia natural más baja | @@FREQUENCY@@ Hz |

## Anexo B - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $q_s$ | Carga de nieve de diseño | Pa |
| $q_{test}$ | Carga de ensayo frontal del módulo | Pa |
| $F$ | Acción de diseño del conjunto | kN |
| $f_1$ | Frecuencia natural más baja | Hz |
