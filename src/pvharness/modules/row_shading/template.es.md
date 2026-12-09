<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio cuantifica la radiación directa que pierde el generador porque cada fila de módulos sombrea a la que tiene detrás.

# Datos de diseño

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Filas | @@ROWS@@ |
| Paso entre filas | @@PITCH@@ m |
| Fondo proyectado de una fila | @@DEPTH@@ m |
| Longitud inclinada de una fila | @@SLOPE@@ m |

# Metodología general de cálculo

Se consideran filas largas y paralelas sobre una superficie horizontal, con un módulo en profundidad. Para el día medio de cada mes se calcula, hora por hora, la parte inclinada de una fila que queda a la sombra de la anterior según el ángulo de perfil del Sol, y se descuenta la radiación directa de esa parte. La primera fila no recibe sombra.

# Desarrollo del cálculo

## Pérdida mensual

@@TABLE_MONTHS@@

# Resultados

@@RESULT_SENTENCE@@

# Conclusiones

@@CONCLUSION@@

El cálculo es geométrico. No incluye el efecto eléctrico de la sombra parcial, la radiación difusa que ocultan las filas, el terreno en pendiente ni obstáculos del entorno.

# Referencias

- Estudio del recurso solar y estudio de implantación del proyecto.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Filas / paso | @@ROWS@@ / @@PITCH@@ m |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° |
