<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

@@CLAUSE_EARTH_INTRO@@

El objeto de este estudio es definir la puesta a tierra de la instalación fotovoltaica y su protección contra contactos indirectos: los dispositivos diferenciales, la resistencia de puesta a tierra de las masas y las verificaciones propias del esquema de conexión a tierra declarado.

# Datos de diseño

| **Parámetro** | **Valor** |
|---|---|
| Esquema de conexión a tierra | @@EARTHING@@ |
| Inversores | @@UNITS@@ |
| Corriente diferencial nominal | @@RCD_MA@@ mA |
| Tensión de contacto límite convencional | @@TOUCH_V@@ V |

# Metodología general de cálculo

La protección contra contactos indirectos depende del esquema de conexión a tierra: el esquema determina qué dispositivo desconecta la alimentación ante una falla y qué valor de resistencia de puesta a tierra o de impedancia del lazo de falla debe verificarse.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $R_A$ | Resistencia de puesta a tierra de las masas | Ω |
| $I_{\Delta n}$ | Corriente diferencial nominal | A |
| $U_L$ | Tensión de contacto límite convencional | V |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
@@CLAUSE_STANDARDS@@

## Formulación de los cálculos

En el esquema TT la resistencia de puesta a tierra de las masas debe cumplir:

$$ R_A \leq \frac{U_L}{I_{\Delta n}} $$

Los demás esquemas no usan este criterio: la memoria indica en su lugar lo que debe verificarse.

# Desarrollo del cálculo

## Protección diferencial

@@CLAUSE_EARTH_RCD@@

## Puesta a tierra

@@CLAUSE_EARTH_FAULT@@

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Esquema de conexión a tierra | @@EARTHING@@ |
| Protección por inversor | @@CLAUSE_EARTH_DEVICE@@ |
| Resistencia de puesta a tierra máxima | @@RA_MAX@@ Ω |

# Conclusiones

El esquema @@EARTHING@@ se protege como se describe. Un profesional matriculado debe verificar los valores en obra antes de la puesta en servicio.

# Referencias

@@CLAUSE_REFERENCES@@

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Esquema de conexión a tierra | @@EARTHING@@ |
| Corriente diferencial nominal | @@RCD_MA@@ mA |
| Tensión de contacto límite convencional | @@TOUCH_V@@ V |

## Anexo B - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $R_A$ | Resistencia de puesta a tierra | Ω |
| $I_{\Delta n}$ | Corriente diferencial nominal | A |
| $U_L$ | Tensión de contacto límite convencional | V |
