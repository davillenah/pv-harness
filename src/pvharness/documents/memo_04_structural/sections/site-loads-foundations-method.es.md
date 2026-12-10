Cada verificación compara una demanda declarada con una capacidad declarada y indica lo que falta cuando alguna de las dos no está disponible. El estudio no tiene límite, factor ni umbral propio: cada uno se lee de los datos, con su fuente, o de las bases de diseño.

## Variables utilizadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $q_s$ | Carga de nieve de diseño del sitio | Pa |
| $q_{test}$ | Carga de ensayo frontal del módulo | Pa |
| $\gamma$ | Factor de seguridad de cargas | - |
| $R_{zone}$ | Resultado de ensayo de una zona (tracción o lateral) | kN |
| $F$ | Acción de diseño del conjunto | kN |
| $k$ | Factor aplicado a la acción de diseño | - |
| $n$ | Apoyos instalados | - |
| $f_1$ | Frecuencia natural más baja de la estructura | Hz |
| $f_{lim}$ | Frecuencia por debajo de la cual la estructura es flexible | Hz |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Carga de ensayo declarada dividida por el factor de seguridad de cargas | Capacidad del módulo frente a la nieve |
| Resultado de ensayo frente a la parte afectada de la acción de diseño | Capacidad a tracción y lateral de cada zona |
| Parte activa más baja frente al nivel de inundación más la holgura exigida | Agua del sitio |
| Frecuencia frente al umbral declarado | Estructura rígida o flexible |

## Formulación

$$ q_s \leq \frac{q_{test}}{\gamma} $$

$$ k \, \frac{F}{n} \leq R_{zone} $$

$$ f_1 \geq f_{lim} \Rightarrow \text{estructura rígida} $$
