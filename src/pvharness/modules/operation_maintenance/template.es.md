<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->


# Introducción

El presente manual reúne la operación del sistema fotovoltaico, su plan de mantenimiento preventivo y los repuestos a mantener en stock. Las cantidades salen del diseño construido; las tareas, sus intervalos y el esfuerzo de cada una son datos de entrada con su fuente, que deben ajustarse a los manuales de los fabricantes.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Potencia del generador | @@KWP@@ kWp |
| Módulos fotovoltaicos | @@MODULES@@ × @@MODULE@@ |
| Strings | @@STRINGS@@ |
| Inversores | @@INVERTERS@@ × @@INVERTER@@ |
| Garantía de producto del módulo | @@PRODUCT_WARRANTY@@ años |
| Garantía de potencia del módulo | @@PERFORMANCE_WARRANTY@@ años |

# Metodología general de cálculo

## Operación

- **Puesta en servicio:** se cierran primero los seccionadores de continua de cada inversor y luego el interruptor de alterna, siguiendo el manual del inversor.
- **Parada:** se abre primero el interruptor de alterna, para que el inversor deje de inyectar, y luego los seccionadores de continua. Los conductores de continua siguen con tensión mientras haya luz.
- **Ante una alarma o una falla:** se consulta el código en el manual del inversor; toda intervención sobre circuitos de continua se hace con el string seccionado y verificando la ausencia de tensión.

## Plan de mantenimiento

Cada tarea se aplica a un alcance del diseño: los módulos, los strings, los inversores o el sistema completo. Donde:

- $n$: unidades del alcance;
- $m$: intervalo entre intervenciones, en meses;
- $h$: horas de trabajo por unidad e intervención.

$$
f = \frac{12}{m} \qquad H = n \, f \, h
$$

$f$ son las intervenciones por año y $H$ las horas de trabajo anuales de la tarea. Los repuestos se calculan como un porcentaje de las unidades del alcance, redondeado hacia arriba y nunca menor al mínimo declarado.

# Desarrollo del cálculo

## Tareas de mantenimiento preventivo

@@TABLE_TASKS@@

# Resultados

## Esfuerzo anual

El plan suma @@ANNUAL_HOURS@@ horas de trabajo por año.

## Repuestos en stock

@@TABLE_SPARES@@

# Conclusiones

El mantenimiento preventivo demanda @@ANNUAL_HOURS@@ horas por año con los intervalos adoptados. Los ensayos periódicos repiten los de la puesta en marcha (FV-PM-01), y sus resultados se comparan con los registrados entonces. Las garantías de los equipos exigen respetar los intervalos de sus fabricantes, que prevalecen sobre este plan.

# Referencias

- IEC 62446-1: Sistemas fotovoltaicos. Requisitos para ensayos, documentación y mantenimiento. Parte 1: sistemas conectados a la red.
- IEC 62446-2: Sistemas fotovoltaicos. Requisitos para ensayos, documentación y mantenimiento. Parte 2: sistemas conectados a la red. Mantenimiento.
- Protocolo de puesta en marcha FV-PM-01 de este proyecto.

# Anexos

## Anexo A - Información de entrada

Las tareas, sus intervalos y horas, y los porcentajes de repuestos son datos de entrada del proyecto, con la fuente indicada en cada caso.
