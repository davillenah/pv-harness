<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

Este estudio compara la irradiación anual de cada superficie con la del plano de referencia.

# Datos de diseño

@@TABLE_SURFACES@@

# Metodología general de cálculo

Se aplica el mismo perfil horario a cada plano y se toma solo la relación entre planos, ponderada por la potencia instalada en cada superficie.

# Desarrollo del cálculo

## Superficies

@@TABLE_SURFACES@@

# Resultados

Pérdida por orientación respecto del plano de referencia: **@@PLANES_LOSS@@ %**.

# Conclusiones

La diferencia de orientación de las superficies equivale a una pérdida anual de **@@PLANES_LOSS@@ %** respecto del plano de referencia (negativa si es una ganancia).

# Referencias

- Estudio del recurso solar y estudio de implantación del proyecto.

# Anexos

## Anexo A - Información de entrada

@@TABLE_SURFACES@@
