<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

## Objeto de la memoria de cálculo

La presente memoria evalúa la viabilidad económica del sistema fotovoltaico: valor actual neto (VAN), tasa interna de retorno (TIR), período de repago y costo nivelado de la energía (LCOE). Es una memoria de uso interno y no forma parte del entregable al cliente.

## Relación con otras memorias de cálculo

Utiliza como información de entrada FV-MC-03-L (potencia del generador de @@KWP@@ kWp), FV-MC-06 (equipos y cantidades de obra) y FV-MC-09 (producción anual y degradación).

# Datos de diseño

| **Dato** | **Valor** |
|---|---|
| Potencia del generador | @@KWP@@ kWp |
| Producción antes de la degradación (P50) | @@E1@@ kWh |
| Producción acumulada en @@YEARS@@ años | @@ACCUMULATED@@ kWh |
| Costo de inversión, costo de O&M, tarifa y tasa de descuento | @@DATA_STATUS@@ |

@@PRODUCTION_BASIS@@

# Metodología general de cálculo

La evaluación compara la inversión inicial con los flujos anuales que produce la energía generada, descontados a la tasa adoptada. La producción de cada año $t$ resulta de la producción P50 antes de la degradación $E_{P50}$, la degradación inicial $d_1$ y la degradación anual $d_a$:

$$ E_t = E_{P50} \left[1 - \frac{d_1 + d_a\,(t-1)}{100}\right] $$

El flujo de cada año es el valor de la energía, con la tarifa $c$ y su escalamiento $e$, menos el costo de operación y mantenimiento:

$$ F_t = E_t\,c\,(1+e)^{t-1} - C_{OM} \qquad F_0 = -I_0 $$

# Desarrollo del cálculo

El valor actual neto con la tasa de descuento $i$ es

$$ VAN = \sum_{t=0}^{n} \frac{F_t}{(1+i)^t} $$

La tasa interna de retorno es la tasa que anula el valor actual neto. El período de repago es el primer año en que la suma de los flujos sin descontar deja de ser negativa. El costo nivelado de la energía es

$$ LCOE = \frac{I_0 + \sum_{t=1}^{n} C_{OM}\,(1+i)^{-t}}{\sum_{t=1}^{n} E_t\,(1+i)^{-t}} $$

# Resultados

@@TABLE_INDICATORS@@

# Conclusiones

@@CONCLUSION@@

# Referencias

- Short, W., Packey, D. J., y Holt, T. (1995). *A Manual for the Economic Evaluation of Energy Efficiency and Renewable Energy Technologies*. NREL/TP-462-5173.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Potencia del generador | @@KWP@@ kWp |
| Producción antes de la degradación (P50) | @@E1@@ kWh |
| Período de evaluación | @@YEARS@@ años |
| Datos económicos | @@DATA_STATUS@@ |

## Anexo B - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $E_t$ | Producción del año $t$ | kWh |
| $I_0$ | Costo de inversión | moneda |
| $C_{OM}$ | Costo anual de operación y mantenimiento | moneda |
| $c$ | Tarifa de la energía | moneda/kWh |
| $i$ | Tasa de descuento | - |
| $n$ | Período de evaluación | años |
