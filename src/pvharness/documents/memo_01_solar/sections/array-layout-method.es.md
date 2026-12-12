@@CLAUSE_METHOD_GOAL@@

## Objetivo de la metodología

@@CLAUSE_METHOD_OBJECTIVE@@

## Secuencia de la implantación

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la implantación del generador](./assets/layout_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la implantación del generador.
:::

Cada etapa utiliza los resultados de la anterior: la geometría de cada disposición determina la cantidad de módulos y, con ella, la potencia pico.

## Variables de la implantación

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
@@CLAUSE_VARIABLE_SIZES@@
| $g$ | Separación entre módulos | m |
| $\beta$ | Inclinación del generador | ° |
| $N_{m}$ | Cantidad de módulos | - |
| $P_{pico}$ | Potencia pico del generador | kWp |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
@@CLAUSE_MODEL_ROW@@
| Proyección horizontal | Ancho ocupado transversalmente y voladizo |

La separación entre módulos y la inclinación son datos de proyecto@@CLAUSE_WIND_TILT_CHECK@@

## Formulación de los cálculos

### Disposición de los módulos

@@CLAUSE_ARRANGEMENT@@

$$ N_{m} = \left\lfloor \frac{L + g}{l_{\parallel} + g} \right\rfloor $$

@@CLAUSE_ARRANGEMENT_LIMIT@@

@@CLAUSE_TRANSVERSE@@

@@CLAUSE_DEPTH_FORMULA@@

@@CLAUSE_OVERHANG@@

$$ v = \max\left(0, \frac{B_{proy} - W}{2}\right) $$

## Alcance de la metodología

La presente memoria define la implantación y la potencia pico del generador. No comprende:

- la verificación del viento y de la inclinación;
- la selección de inversores;
- la estimación de la producción.

El cálculo de sombras se desarrolla en el capítulo de horizonte y sombras de esta memoria, y los demás análisis en memorias complementarias específicas.
