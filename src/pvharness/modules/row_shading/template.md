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

La pérdida anual del campo es **@@ANNUAL_LOSS@@ %** de la irradiación sobre el plano de los módulos.

# Conclusiones

La pérdida anual por sombra directa entre filas es de @@ANNUAL_LOSS@@ %. El estudio de producción la descuenta.

El cálculo es geométrico. No incluye el efecto eléctrico de la sombra parcial, la radiación difusa que ocultan las filas, el terreno en pendiente ni obstáculos del entorno.

# Referencias

- Estudio del recurso solar y estudio de implantación del proyecto.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Filas / paso | @@ROWS@@ / @@PITCH@@ m |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° |
