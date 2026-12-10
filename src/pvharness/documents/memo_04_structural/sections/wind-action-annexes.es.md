## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Velocidad básica del viento | @@BASIC_SPEED_SHORT@@ m/s |
| Exposición / categoría de riesgo | @@EXPOSURE@@ / @@RISK_CATEGORY@@ |
| Altura de la cubierta | @@MEAN_HEIGHT@@ m |
| Inclinación | @@TILT@@° |
| Superficie del generador | @@TOTAL_AREA@@ m² |
| Peso propio | @@DEAD_KN@@ kN |
| Levantamiento global | @@UPLIFT_KN@@ kN |

## Anexo B - Evidencia gráfica

### Presiones y esfuerzos

![Presiones netas de diseño por zona del campo](./assets/zone_pressures.png)

![Levantamiento global por viento frente al peso propio del generador](./assets/uplift_vs_weight.png)

![Succión de diseño por zona frente a la capacidad de diseño posterior del módulo](./assets/capacity_vs_suction.png)

### Esquema de acciones

![Esquema de la sección del generador con la acción del viento](./assets/wind_section.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo de la acción del viento](./assets/wind_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $V$ | Velocidad básica del viento | m/s |
| $K_z$ | Coeficiente de exposición | - |
| $q_h$ | Presión dinámica | N/m² |
| $G$ | Factor de ráfaga | - |
| $p$ | Presión neta de diseño | kPa |
| $\theta$ | Inclinación del generador | ° |
