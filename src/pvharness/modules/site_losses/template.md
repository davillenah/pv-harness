# Introducción

Este estudio calcula la pérdida por ángulo de incidencia del plano de los módulos y registra la pérdida por obstáculos.

# Datos de diseño

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Coeficiente $b_0$ | @@B0@@ |

# Metodología general de cálculo

Se aplica el modelo ASHRAE a la radiación directa de cada hora del día medio de cada mes, y la pérdida se refiere a la irradiación total sobre el plano.

$$ IAM = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right) $$

# Desarrollo del cálculo

## Obstáculos

@@OBSTACLES@@

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Pérdida por ángulo de incidencia | @@INCIDENCE_LOSS@@ % |

# Conclusiones

La pérdida anual por ángulo de incidencia es de **@@INCIDENCE_LOSS@@ %**. @@OBSTACLES@@

# Referencias

- ASHRAE 93. Modelo de modificador por ángulo de incidencia.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° (Norte hacia el Este) |
| Coeficiente $b_0$ | @@B0@@ |
