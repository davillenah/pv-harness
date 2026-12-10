La acción del viento sobre una instalación fotovoltaica de baja inclinación se determina a partir de la presión dinámica en la altura de la cubierta y de coeficientes de presión que dependen de la geometría y de la zona del campo.

## Objetivo de la metodología

La metodología aplica el reglamento CIRSOC 102-25 (artículos 2.4.3 y 5.5) para determinar las presiones netas de diseño sobre el generador, tratado como una cubierta aislada de una sola agua.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la acción del viento](./assets/wind_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la acción del viento.
:::

La presión dinámica se combina con los coeficientes de presión para obtener las presiones por zona, de las que se derivan las resultantes globales y las reacciones en los soportes.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $V$ | Velocidad básica del viento | m/s |
| $K_z$ | Coeficiente de exposición de presión dinámica | - |
| $K_{zt}$ | Factor topográfico | - |
| $K_d$ | Factor de direccionalidad | - |
| $K_e$ | Factor de altitud | - |
| $q_h$ | Presión dinámica a la altura de la cubierta | N/m² |
| $G$ | Factor de efecto de ráfaga | - |
| $C_{N}$ | Coeficiente de presión neta | - |
| $p$ | Presión neta de diseño | kPa |
| $\theta$ | Inclinación del generador | ° |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| CIRSOC 102-25, ecuación 1.13-1 | Presión dinámica |
| CIRSOC 102-25, Figura 2.4-4 | Sistema principal resistente: coeficientes globales |
| CIRSOC 102-25, Figura 5.5-1 | Componentes y revestimientos: coeficientes locales |
| Flujo libre y flujo obstruido | Envolvente de presiones y succiones |
| CIRSOC 102-25, Tabla 2.4-1 | Fuerzas de fricción |

La presión neta resulta del producto de la presión dinámica, el factor de ráfaga y el coeficiente de presión neta correspondiente a cada zona.

## Formulación de los cálculos

### Presión dinámica

$$ q_h = 0{,}613 \cdot K_z \cdot K_{zt} \cdot K_d \cdot K_e \cdot V^2 \quad [N/m^2] $$

$$ q_h = 0{,}613 \cdot @@KZ@@ \cdot @@TOPOGRAPHY_FACTOR@@ \cdot @@DIRECTIONALITY_FACTOR@@ \cdot @@ALTITUDE_FACTOR@@ \cdot @@BASIC_SPEED_SHORT@@^2 = @@QH@@\;N/m^2 = @@QH_KPA@@\;kPa $$

### Presión neta sobre el generador

El Reglamento CIRSOC 102 no contiene un procedimiento específico para generadores fotovoltaicos. Dado que el campo de módulos es un plano único, inclinado y con flujo libre en la cara inferior, se lo asimila a una **cubierta aislada de una sola agua**, cuyos coeficientes de presión neta ya incluyen el efecto combinado de la cara superior e inferior:

$$ p = q_h \cdot G \cdot C_{N} \quad [N/m^2] $$

Siendo $C_{N} > 0$ una presión hacia abajo y $C_{N} < 0$ una succión (levantamiento). Los coeficientes dependen del bloqueo bajo el plano:

- flujo libre: bloqueo igual o menor que el 50 %;
- flujo obstruido: bloqueo mayor que el 50 %.

@@UNDER_STRUCTURE_USE@@, por lo que se adopta la envolvente de ambas condiciones. Los coeficientes **globales** (Figura 2.4-4, vientos a 0° y 180°, casos A y B, promedio de las mitades de barlovento y sotavento) se utilizan para las estructuras que soportan el generador. Los **locales** (Figura 5.5-1) se utilizan para módulos, rieles y grampas, con un ancho de zona $a = @@ZONE_WIDTH@@$ m: zona A es la zona 1 de la figura para el área de un módulo, zona B las zonas 2 y 3 para el área de un módulo, y zona C la zona 3 para el área de una grampa.

## Rango de validez

Las Figuras 2.4-4 y 5.5-1 son válidas para $@@RATIO_LOW@@ \leq h/L \leq @@RATIO_HIGH@@$. @@RANGE_NOTE@@

![Esquema de la sección del generador con la acción del viento](./assets/wind_section.png){ width=65% }

::: {custom-style="Anexo"}
Figura 2. Esquema de la sección del generador con la acción del viento.
:::

## Alcance de la metodología

La presente memoria determina las acciones del viento sobre el generador y las cargas que éste transmite a la estructura.

- la verificación de la estructura existente;
- el diseño de las fundaciones;
- el análisis sísmico;
- la verificación a fatiga.

Los análisis anteriores se desarrollan en memorias complementarias específicas.
