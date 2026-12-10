<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente documento reúne los equipos, materiales y cables del sistema fotovoltaico definido en las memorias de cálculo, como base para la cotización y la compra.

# Datos de diseño

| **Dato** | **Valor** |
|---|---|
| Módulos fotovoltaicos | @@N@@ |
| Potencia del generador | @@KWP@@ kWp |
| Inversores | @@INVERTERS@@ |
| Strings | @@STRINGS@@ |

# Metodología general de cálculo

Cada cantidad se identifica según su origen: **calculada**, cuando resulta del diseño; **estimada**, cuando es un valor adoptado en los datos del proyecto; y **a definir**, cuando faltan datos para determinarla.

# Desarrollo del cálculo

La longitud de cada cable de continua se indica por polaridad y es la mitad del circuito de ida y vuelta de su string. La longitud de los alimentadores de alterna es la máxima adoptada en el diseño de alterna.

# Resultados

## Equipos y materiales

@@TABLE_MATERIALS@@

## Cables

@@TABLE_CABLES@@

# Conclusiones

El conductor de continua suma @@DC_TOTAL@@ m entre ambas polaridades y los alimentadores de alterna de los inversores @@AC_TOTAL@@ m. Quedan @@PENDING@@ ítems a definir antes de comprar. Las longitudes deben ajustarse al recorrido real.

# Referencias

- Memorias de cálculo FV-MC-03-L y FV-MC-06 de este proyecto.

# Anexos

## Anexo A - Información de entrada

Las mismas listas se entregan como planillas: [materiales](./assets/materials.csv) y [cables](./assets/cables.csv).
