<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio determina la demanda de energía, el banco de baterías y el balance mensual de un sistema fotovoltaico @@SYSTEM@@ de @@KWP@@ kWp.

# Datos de diseño

@@TABLE_LOADS@@

| **Parámetro** | **Valor** |
|---|---|
| Profundidad de descarga admitida | @@DOD_PCT@@ % |
| Rendimiento de carga y de descarga | @@CHARGE_PCT@@ % y @@DISCHARGE_PCT@@ % |
| Rendimiento del inversor | @@INVERTER_PCT@@ % |
| Capacidad de cada batería | @@UNIT_KWH@@ kWh |
| Días de autonomía (sistema aislado) | @@AUTONOMY_DAYS@@ |
| Horas de respaldo (sistema híbrido) | @@BACKUP_HOURS@@ |
| Índice de rendimiento del generador | @@PR@@ |
| Grupo electrógeno de respaldo | @@GENERATOR@@ |

# Metodología general de cálculo

La demanda diaria es la suma, para cada carga, de la cantidad por la potencia y por las horas de uso. La potencia continua considera la simultaneidad, y la potencia de arranque suma el mayor pico de un equipo. El inversor se dimensiona sobre la potencia continua con un margen de @@MARGIN@@.

En un sistema aislado el banco almacena la demanda de los días de autonomía; en uno híbrido, la potencia de las cargas esenciales durante las horas de respaldo. En ambos casos se corrige por la profundidad de descarga y los rendimientos de descarga y del inversor.

El balance compara, para el día medio de cada mes, la energía generada con la necesaria. Toda la energía se hace pasar por la batería, lo que es conservador. No describe secuencias de días nublados: estas se cubren con la autonomía adoptada.

# Desarrollo del cálculo

## Demanda

| **Resultado** | **Valor** |
|---|---|
| Energía diaria total | @@DAILY_KWH@@ kWh |
| Energía diaria de cargas esenciales | @@ESSENTIAL_KWH@@ kWh |
| Potencia continua | @@CONTINUOUS_KW@@ kW |
| Potencia continua esencial | @@ESSENTIAL_KW@@ kW |
| Potencia con arranque | @@SURGE_KW@@ kW |

## Balance mensual

@@TABLE_MONTHS@@

# Resultados

| **Resultado** | **Valor** |
|---|---|
| Potencia mínima del inversor | @@INVERTER_KW@@ kW |
| Capacidad requerida del banco | @@REQUIRED_KWH@@ kWh |
| Banco adoptado | @@UNITS@@ baterías, @@INSTALLED_KWH@@ kWh |
| Régimen de descarga | @@DISCHARGE_C@@ C (máximo @@MAX_C@@ C) |
| Mes crítico | @@WORST_MONTH@@ |
| Potencia fotovoltaica necesaria en el mes crítico | @@PV_REQUIRED@@ kWp |
| Excedente anual | @@SURPLUS@@ kWh |
| Déficit anual | @@DEFICIT@@ kWh |

# Conclusiones

@@VERDICT@@

# Referencias

- Memorias de recurso solar y de implantación de este proyecto.
- Datos de cargas y de equipos incluidos en los datos del proyecto.

# Anexos

## Anexo A - Alcance

Quedan fuera de este estudio la selección del inversor, del regulador y de las protecciones de las baterías, y la simulación horaria.
