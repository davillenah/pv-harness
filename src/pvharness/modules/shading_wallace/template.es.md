<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->

# Introducción

El presente estudio tiene por objeto cuantificar las pérdidas de irradiación solar por sombras sobre el generador fotovoltaico aplicando el método de Wallace, descrito en el Anexo C de la Guía del Recurso Solar de la Subsecretaría de Energías Renovables y Eficiencia Energética. Se desarrolla como alternativa a la memoria FV-MC-05, que resuelve el mismo problema por trazado de rayos, con el fin de comparar ambos procedimientos.

El método de Wallace compara el perfil de los obstáculos del entorno, expresado en coordenadas de acimut y elevación, con un ábaco de asoleamiento que divide la trayectoria anual del Sol en celdas. A cada celda corresponde un porcentaje de la irradiación global anual del plano, que depende de su inclinación y orientación y que se pierde cuando un obstáculo cubre la celda. La pérdida total es la suma de las contribuciones de las celdas cubiertas, ponderadas por la fracción cubierta.

@@OBSTRUCTION@@ Como el campo tiene @@LENGTH@@ m de longitud, el perfil de obstáculos varía de un extremo al otro, por lo que el método se aplica por grupos de módulos y no desde un único punto.

El resultado final del estudio es la pérdida anual por sombras del generador según el método de Wallace.

# Datos de diseño

Los datos del emplazamiento y del plano de captación son los de las memorias anteriores. @@SURVEY_NOTE@@

![Imagen aérea de la zona de implantación](./assets/zona_de_implantacion.png){ width=75% }

::: {custom-style="Anexo"}
Figura 1. Imagen aérea de la zona de implantación.
:::

@@TABLE_DATA@@

@@NOTE@@

# Metodología general de cálculo

La energía que pierde un generador por sombras no depende solo de la superficie sombreada, sino del momento del año y del día en que la sombra aparece. El método de Wallace resuelve esta dependencia con un ábaco que reparte la trayectoria anual del Sol en celdas con un peso conocido.

## Objetivo de la metodología

La metodología determina el porcentaje de la irradiación global anual que pierde la superficie por efecto de los obstáculos del entorno.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia del método de Wallace para el cálculo de pérdidas por sombras](./assets/w_wallace_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 2. Secuencia del método de Wallace para el cálculo de pérdidas por sombras.
:::

Cada etapa utiliza los resultados de la anterior: el perfil de obstáculos se superpone al ábaco, la fracción cubierta de cada celda se pondera con la tabla de referencia y la suma de las contribuciones da la pérdida total.

## Variables empleadas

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

## Formulación de los cálculos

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

# Desarrollo del cálculo

## Perfil de obstáculos

@@PROFILE_NOTE@@

## Ábaco de asoleamiento

@@ABACUS@@

![Ábaco de asoleamiento con el perfil de obstáculos visto desde el primer módulo](./assets/w_profile_chart.png){ width=85% }

::: {custom-style="Anexo"}
Figura 3. Ábaco de asoleamiento con el perfil de obstáculos visto desde el primer módulo.
:::

@@ABACUS_COMMENT@@

## Tabla de referencia

@@TABLE_INTRO@@

@@TABLE_REFERENCE@@

## Pérdidas por grupo de módulos

@@GROUP_COMMENT@@

@@TABLE_GROUPS@@

![Pérdida por sombras según la posición a lo largo del campo (método de Wallace)](./assets/w_loss_by_group.png){ width=75% }

::: {custom-style="Anexo"}
Figura 4. Pérdida por sombras según la posición a lo largo del campo (método de Wallace).
:::

## Pérdida del generador

La pérdida del generador es el promedio de las pérdidas de los grupos, ponderado por su número de módulos.

@@TABLE_HEIGHTS@@

<!--
## Verificación del procedimiento

@@VALIDATION@@
-->

<!--
# Comparación con la memoria FV-MC-05

La memoria FV-MC-05 calcula la pérdida por trazado de rayos sobre las componentes horarias de la radiación de los días medios de cada mes y descuenta solo la componente directa. El método de Wallace trabaja sobre la irradiación global y reparte el año en celdas. Los resultados, para las mismas alturas de @@OBSTACLE@@, son:

@@TABLE_COMPARISON@@

![Comparación entre el trazado de rayos (FV-MC-05) y el método de Wallace (FV-MC-05-W)](./assets/w_method_comparison.png){ width=70% }

::: {custom-style="Anexo"}
Figura 5. Comparación entre el trazado de rayos (FV-MC-05) y el método de Wallace (FV-MC-05-W).
:::

@@COMPARISON_COMMENT@@

- Wallace descuenta toda la irradiación global de la celda cubierta, incluida la componente difusa, que en realidad llega a la superficie aun con el Sol tapado; el trazado de rayos descuenta solo la componente directa.
- Las fracciones se redondean a cuartos de celda, de modo que una sombra ligera sobre una celda cuenta como 25 % de su peso.
- @@TABLE_DIFFERENCE@@
- Las celdas representan el año por franjas de declinación y no por días medios.
-->

# Resultados

@@TABLE_RESULTS@@

# Conclusiones

@@CONCLUSION@@

<!--
El método es más conservador que el trazado de rayos de la memoria FV-MC-05, porque considera la irradiación global y no solo la directa. Ambos métodos coinciden en lo esencial: la pérdida es concentrada en los primeros módulos y su magnitud depende de la altura de @@OBSTACLES@@, que debe relevarse.

Como criterio de uso, el método de Wallace resulta adecuado como cota superior de la pérdida y por tratarse del procedimiento publicado por la Subsecretaría de Energías Renovables, mientras que el trazado de rayos estima mejor la pérdida energética real al separar las componentes. La decisión entre ambos queda a criterio del proyectista.
-->

# Referencias

- Wallace, C. (2017). *Cálculo y elaboración de los discos de irradiación solar para todas las provincias de la República Argentina*. Tesis de la Maestría en Energías Renovables.
- Subsecretaría de Energías Renovables y Eficiencia Energética. *Guía del Recurso Solar*, Anexo C: Cálculo de pérdidas de irradiación solar por sombras (Anexos C1 y C2).
- Duffie, J. A., y Beckman, W. A. (2013). *Solar Engineering of Thermal Processes*.

# Anexos

## Anexo A - Información de entrada

@@TABLE_INPUT@@

## Anexo B - Evidencia gráfica

### Emplazamiento

![Imagen aérea de la zona de implantación](./assets/zona_de_implantacion.png)

### Ábaco y perfil de obstáculos

![Ábaco de asoleamiento con el perfil de obstáculos visto desde el primer módulo](./assets/w_profile_chart.png)

### Resultados

![Pérdida por sombras según la posición a lo largo del campo (método de Wallace)](./assets/w_loss_by_group.png)

### Diagramas y esquemas de cálculo

![Secuencia del método de Wallace para el cálculo de pérdidas por sombras](./assets/w_wallace_sequence.png)

## Anexo C - Trazabilidad de variables

| Variable | Descripción | Unidad |
|---|---|---|
| $\gamma_P$ | Acimut del punto | ° |
| $\alpha_P$ | Elevación del punto | ° |
| $\psi_C$ | Corrección de coordenadas | ° |
| $f_{ij}$ | Fracción de celda cubierta | - |
| $T_{ij}$ | Peso anual de la celda | % |
| $P$ | Pérdida anual por sombras | % |
