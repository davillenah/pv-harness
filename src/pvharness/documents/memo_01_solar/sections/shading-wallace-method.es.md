La energía que pierde un generador por sombras no depende solo de la superficie sombreada, sino del momento del año y del día en que la sombra aparece. El método de Wallace resuelve esta dependencia con un ábaco que reparte la trayectoria anual del Sol en celdas con un peso conocido.

## Objetivo de la metodología

La metodología determina el porcentaje de la irradiación global anual que pierde la superficie por efecto de los obstáculos del entorno.

## Secuencia del ábaco de asoleamiento

La secuencia de cálculo adoptada es la siguiente:

![Secuencia del método de Wallace para el cálculo de pérdidas por sombras](./assets/w_wallace_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia del método de Wallace para el cálculo de pérdidas por sombras.
:::

Cada etapa utiliza los resultados de la anterior: el perfil de obstáculos se superpone al ábaco, la fracción cubierta de cada celda se pondera con la tabla de referencia y la suma de las contribuciones da la pérdida total.

## Variables del ábaco de asoleamiento

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $\gamma_P$ | Acimut del punto del obstáculo (Este positivo) | ° |
| $\alpha_P$ | Elevación del punto del obstáculo | ° |
| $\psi_C$ | Corrección entre el sistema de coordenadas y el cardinal | ° |
| $f_{ij}$ | Fracción de la celda cubierta (0, 0,25, 0,5, 0,75 ó 1) | - |
| $T_{ij}$ | Porcentaje de irradiación anual de la celda | % |
| $P$ | Pérdida anual por sombras | % |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Wallace (2017), Anexo C de la Guía del Recurso Solar | Ábaco de asoleamiento y tablas de referencia |
| Conversión cartesianas a esféricas | Perfil de obstáculos en acimut y elevación |
| Celdas A–D × 1–14 | Reparto anual de la trayectoria solar |
| Factor de llenado en cuartos | Fracción de celda cubierta |

## Formulación del ábaco de asoleamiento

Las coordenadas de un punto del obstáculo, respecto de un origen ubicado en el módulo, se convierten a acimut y elevación mediante

$$ \gamma_P = 90^\circ - \tan^{-1}\left(\frac{y}{x}\right) + \psi_C \qquad \alpha_P = \tan^{-1}\left(\frac{z}{\sqrt{x^2 + y^2}}\right) $$

Para cada celda del ábaco se calcula la fracción cubierta $f_{ij}$ y la pérdida total resulta

$$ P = \sum_{i,j} f_{ij} \cdot T_{ij} $$

## Alcance de la metodología

La presente memoria determina la pérdida por sombras del generador con el método de Wallace.

No se incluyen los siguientes análisis:

- el cálculo de las pérdidas por ángulo de incidencia;
- las pérdidas por desajuste eléctrico en sombreado parcial;
- la selección de módulos e inversores;
- la evaluación económica.
