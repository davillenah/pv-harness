<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->


# Introducción

La presente memoria evalúa una batería en el sistema conectado a la red para aumentar el autoconsumo: cuánta energía fotovoltaica adicional aprovecha el sitio, cuánto se reducen la exportación y la compra de energía a la red, y cuántos ciclos hace la batería por año.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Energía útil de la batería, $E_b$ | @@USABLE@@ kWh |
| Potencia de carga y descarga, $P_b$ | @@POWER@@ kW |
| Rendimiento de ida y vuelta, $\eta_{rt}$ | @@ETA_RT@@ % |
| Fuente de los datos de la batería | @@SOURCE@@ |
| Producción fotovoltaica anual (FV-MC-03) | @@PV@@ kWh |
| Consumo anual del sitio | @@LOAD@@ kWh |

# Metodología general de cálculo

Para el día medio de cada mes se toma la potencia fotovoltaica de cada hora (FV-MC-03) y el perfil de consumo de 24 horas declarado. En cada hora el excedente fotovoltaico sobre el consumo carga la batería y el déficit la descarga, dentro de su potencia y de su energía útil. El rendimiento de ida y vuelta se reparte por igual entre la carga y la descarga. Donde:

- $SOC$: energía almacenada al final de la hora;
- $C$, $D$: energía cargada y descargada en la hora;
- $\eta$: rendimiento de carga y de descarga.

$$
\eta = \sqrt{\eta_{rt}} \qquad SOC_{h} = SOC_{h-1} + C \, \eta - \frac{D}{\eta}
$$

El día medio se repite hasta que la carga a medianoche se estabiliza, y el resultado se multiplica por los días del mes. El autoconsumo es la parte de la producción que usa el sitio, directamente o a través de la batería; la autarquía, la parte del consumo que cubre la energía fotovoltaica.

# Desarrollo del cálculo

| Energía anual | Sin batería [kWh] | Con batería [kWh] |
|------------|---------:|---------:|
| Uso directo de la producción | @@DIRECT@@ | @@DIRECT@@ |
| Cargada en la batería | – | @@CHARGED@@ |
| Entregada por la batería | – | @@DISCHARGED@@ |
| Exportada a la red | @@EXPORT_0@@ | @@EXPORT_1@@ |
| Comprada a la red | @@IMPORT_0@@ | @@IMPORT_1@@ |

Las pérdidas de la batería suman @@LOSS@@ kWh por año.

# Resultados

| Indicador | Sin batería | Con batería |
|------------|---------:|---------:|
| Autoconsumo de la producción | @@SC_0@@ % | @@SC_1@@ % |
| Autarquía del sitio | @@AU_0@@ % | @@AU_1@@ % |
| Ciclos equivalentes por año | – | @@CYCLES@@ |

# Conclusiones

Con la batería adoptada el autoconsumo pasa de @@SC_0@@ % a @@SC_1@@ % y la autarquía de @@AU_0@@ % a @@AU_1@@ %, con @@CYCLES@@ ciclos equivalentes por año. El día medio suaviza la variación entre días, por lo que el resultado es una estimación; la degradación de la batería con los ciclos debe verificarse con la garantía del fabricante.

# Referencias

- Memoria de cálculo FV-MC-03 de este proyecto (producción y perfil de consumo).
- Hoja de datos de la batería, según se indica.

# Anexos

## Anexo A - Información de entrada

Los datos de la batería son datos de entrada del proyecto, con su fuente.
