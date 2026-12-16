<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->



# Introducción

El presente estudio determina cuándo y durante cuánto tiempo en el año la luz solar reflejada por los módulos alcanza a cada receptor declarado en el entorno del sitio: viviendas, rutas, torres de control o trayectorias de aproximación de aeronaves. Es un estudio geométrico del reflejo especular sobre el plano de los módulos; no evalúa la intensidad del reflejo ni su efecto sobre la visión.

# Datos de diseño

@@RECEPTORS@@

| Parámetro | Valor |
|------------|---------|
| Tolerancia angular del haz reflejado | @@TOLERANCE@@ ° |
| Fuente de la tolerancia | @@TOLERANCE_SOURCE@@ |
| Paso de cálculo | @@STEP@@ min |

# Metodología general de cálculo

Para cada paso del día y cada día del año se calcula la dirección del sol y, cuando ilumina la cara frontal de los módulos, la dirección del haz reflejado por su plano, con la inclinación y la orientación del generador. Un receptor recibe el reflejo cuando el ángulo entre el haz reflejado y la dirección del generador al receptor no supera la tolerancia angular declarada, que representa el tamaño aparente del sol y la dispersión de la superficie de los módulos. Los horarios se expresan en hora solar.

# Desarrollo del cálculo

@@RESULTS@@

# Resultados

@@SUMMARY@@

# Conclusiones

El estudio identifica los receptores expuestos y la época y el horario del reflejo. Cerca de aeropuertos, el resultado se presenta a la autoridad aeronáutica con su metodología, y una exposición no aceptada se resuelve con otra orientación del generador, módulos con vidrio antirreflejo o pantallas.

# Referencias

- Inclinación y orientación del generador y latitud del sitio de este proyecto.
- Receptores y tolerancia angular según la fuente indicada.

# Anexos

## Anexo A - Información de entrada

Los receptores, su rumbo y su elevación aparente desde el generador, y la tolerancia angular, son datos de entrada del proyecto, con su fuente.
