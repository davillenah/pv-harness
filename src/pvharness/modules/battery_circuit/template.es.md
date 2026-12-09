<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

Este estudio dimensiona el circuito de continua del banco de baterías: corrientes, protección y conductor.

# Datos de diseño

| **Parámetro** | **Valor** |
|---|---|
| Tensión nominal / mínima del banco | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Potencia del inversor | @@INVERTER_KW@@ kW |
| Potencia pico del generador | @@KWP@@ kWp |
| Longitud del circuito | @@LENGTH@@ m |

# Metodología general de cálculo

La corriente de descarga se toma a la tensión mínima del banco y la del regulador a la nominal. La protección cubre la mayor de ambas con su margen, y el conductor debe admitir la protección y cumplir la caída de tensión.

$$ I_d = \frac{P_{inv}}{\eta \cdot V_{min}} \qquad I_c = \frac{P_{pv}}{V_n} \cdot k $$

# Desarrollo del cálculo

## Corrientes

| **Parámetro** | **Valor** |
|---|---|
| Corriente de descarga | @@DISCHARGE@@ A |
| Corriente del regulador de carga | @@CONTROLLER@@ A |

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Protección | @@PROTECTION@@ A |
| Conductor | @@SECTION@@ mm² (capacidad @@AMPACITY@@ A): @@RESULT@@ |
| Caída de tensión | @@DROP@@ % (límite @@LIMIT@@ %) |

# Conclusiones

@@CONCLUSION@@

# Referencias

- IEC 62548. *Photovoltaic (PV) arrays – Design requirements*.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Tensión nominal / mínima del banco | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Potencia del inversor | @@INVERTER_KW@@ kW |
| Potencia pico del generador | @@KWP@@ kWp |
| Longitud del circuito | @@LENGTH@@ m |
