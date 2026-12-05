# Introducción

El presente estudio tiene por objeto definir la implantación del generador fotovoltaico sobre la estructura existente: la cantidad de módulos que caben, la potencia pico resultante y la geometría del campo en planta.

La potencia del generador no se determina a partir de una demanda: el generador se instala sobre una estructura metálica existente de @@AVAILABLE_LENGTH@@ m de longitud y @@AVAILABLE_WIDTH@@ m de ancho, por lo que la superficie disponible, y no el consumo, es el factor que limita la potencia. Por este motivo el dimensionamiento se resuelve por área disponible.

La disposición de los módulos depende de la inclinación y del acimut definidos en la memoria FV-MC-01 y de las medidas del módulo adoptado en la memoria FV-MC-02. La inclinación se toma como dato de partida y se valida en la memoria FV-MC-04.

El resultado final de la memoria es la cantidad de módulos, la potencia pico del generador y su distribución sobre la estructura, que constituyen los datos de entrada del cálculo del viento, de las sombras, de la selección de inversores y del diseño eléctrico.

# Datos de diseño

Los datos de partida son las dimensiones de la estructura existente, informadas por el cliente, la orientación del generador y las medidas del módulo adoptado.

## Estructura disponible

| **Parámetro** | **Valor** | **Origen** |
|---|---|---|
| Longitud de la estructura | @@AVAILABLE_LENGTH@@ m | Cliente |
| Ancho de la estructura | @@AVAILABLE_WIDTH@@ m | Cliente |
| Superficie de la franja | @@STRIP_AREA@@ m² | Cálculo |
| Acimut del generador | @@AZIMUTH@@° (N→E) | FV-MC-01 |
| Inclinación de partida | @@TILT@@° | FV-MC-01 |
| Separación entre módulos | @@MODULE_GAP_MM@@ mm | Criterio de proyecto |

## Módulo adoptado

El módulo es el definido en FV-MC-02: @@MODULE_MODEL@@, de @@MODULE_POWER@@ Wp y @@MODULE_LENGTH_MM@@ × @@MODULE_WIDTH_MM@@ mm.

# Metodología general de cálculo

La implantación determina cuántos módulos caben en la longitud de la estructura y cuánto sobresalen respecto de su ancho, según la disposición elegida.

## Objetivo de la metodología

La metodología compara disposiciones de los módulos, apaisada y vertical, y adopta la que mejor aprovecha la estructura disponible.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo de la implantación del generador](./assets/secuencia_implantacion.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo de la implantación del generador.
:::

Cada etapa utiliza los resultados de la anterior: la geometría de cada disposición determina la cantidad de módulos y, con ella, la potencia pico.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $L$ | Longitud de la estructura | m |
| $W$ | Ancho de la estructura | m |
| $a$, $b$ | Lados del módulo paralelo y transversal a la estructura | m |
| $g$ | Separación entre módulos | m |
| $\beta$ | Inclinación del generador | ° |
| $N$ | Cantidad de módulos | - |
| $P_{pico}$ | Potencia pico del generador | kWp |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| Disposición en una fila | Cantidad de módulos a lo largo de la estructura |
| Proyección horizontal | Ancho ocupado transversalmente y voladizo |

La separación entre módulos y la inclinación son datos de proyecto; la inclinación se valida frente al viento en la memoria FV-MC-04.

## Formulación de los cálculos

### Disposición de los módulos

Los módulos se disponen en una sola fila a lo largo de la estructura. Si el lado del módulo paralelo a la estructura es $a$ (en m) y la separación entre módulos es $g$, la cantidad que cabe en la longitud $L$ es:

$$ N = \left\lfloor \frac{L + g}{a + g} \right\rfloor $$

Esta es la cantidad geométrica máxima. De ella se descuentan las posiciones necesarias para la holgura en los extremos, los cortes de dilatación y los pasos de mantenimiento definidos en la memoria FV-MC-02.

El ancho que ocupa cada módulo transversalmente a la estructura, proyectado sobre el plano horizontal, es:

$$ b_{proy} = b \cdot \cos\beta $$

donde $b$ es el lado del módulo transversal a la estructura y $\beta$ la inclinación. El vuelo por lado, respecto del ancho $W$ de la estructura, es:

$$ v = \max\left(0, \frac{b_{proy} - W}{2}\right) $$

## Alcance de la metodología

La presente memoria define la implantación y la potencia pico del generador.

- la verificación del viento y de la inclinación;
- el cálculo de sombras;
- la selección de inversores;
- la estimación de la producción.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Comparación de disposiciones

Se comparan tres disposiciones, con inclinación $\beta = @@TILT@@^\circ$ hacia el acimut de @@AZIMUTH@@°. Las opciones A y B emplean el módulo adoptado en FV-MC-02; la opción C se incluye como referencia con un módulo de menor formato.

| **Op.** | **Módulo** | **Disposición** | **N°** | **kWp** | **Ancho proyectado [m]** | **Vuelo por lado [m]** | **Área módulos [m²]** | **Efic. [%]** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_OPTIONS@@

- **Opción A (apaisada):** presenta un vuelo de @@LANDSCAPE_OVERHANG@@ m por lado sobre el ancho de @@AVAILABLE_WIDTH@@ m, con la menor superficie expuesta al viento, y alcanza el @@LANDSCAPE_SHARE_PCT@@ % de la potencia de la opción B.
- **Opción B (vertical):** presenta un voladizo de @@PORTRAIT_OVERHANG@@ m por lado.
- **Opción C (vertical, módulo menor):** voladizo de @@REFERENCE_OVERHANG@@ m por lado y @@REFERENCE_KWP@@ kWp.

![Planta del campo fotovoltaico y detalle del vuelo de los módulos respecto de la estructura existente](./assets/planta_campo_fv.png){ width=90% }

::: {custom-style="Anexo"}
Figura 2. Planta del campo fotovoltaico y detalle del vuelo de los módulos respecto de la estructura existente.
:::

> **Nota.** El vuelo lateral corresponde al módulo en posición @@ADOPTED_ORIENTATION@@ sobre una estructura de @@AVAILABLE_WIDTH@@ m. Su fijación y el efecto del viento sobre los bordes se analizan en la memoria FV-MC-04.

## Disposición adoptada

Se adopta la **Opción @@ADOPTED_OPTION@@**, correspondiente a la configuración seleccionada en la memoria FV-MC-02: @@ADOPTED_COUNT@@ módulos de @@MODULE_POWER@@ Wp en disposición @@ADOPTED_ORIENTATION@@, **@@ADOPTED_KWP@@ kWp**.

| **Parámetro** | **Valor** |
|---|---|
| Cantidad de módulos | @@ADOPTED_COUNT@@ |
| Potencia pico | @@ADOPTED_KWP@@ kWp |
| Paso entre módulos | @@ADOPTED_PITCH_MM@@ mm |
| Longitud ocupada | @@ADOPTED_OCCUPIED@@ m de @@AVAILABLE_LENGTH@@ m |
| Tramos de riel | @@ADOPTED_SEGMENTS@@ |
| Cortes de dilatación | @@ADOPTED_BREAKS@@ |
| Pasos de mantenimiento | @@ADOPTED_WALKWAYS@@ |
| Longitud libre en cada extremo | @@ADOPTED_END_CLEARANCE@@ m |
| Ancho proyectado | @@ADOPTED_PROJECTED_WIDTH@@ m |
| Vuelo por lado | @@ADOPTED_OVERHANG@@ m |
| Elevación del borde alto sobre el bajo | @@ADOPTED_RISE@@ m |
| Superficie de módulos | @@ADOPTED_AREA@@ m² |

El voladizo de @@ADOPTED_OVERHANG@@ m por lado de la disposición adoptada condiciona la acción del viento sobre el generador, que se verifica en FV-MC-04 junto con la inclinación.

# Resultados

## Resumen

| **Resultado** | **Valor** |
|---|---|
| Cantidad de módulos | @@ADOPTED_COUNT@@ |
| Potencia pico | @@ADOPTED_KWP@@ kWp |
| Distribución | Una fila de @@ADOPTED_COUNT@@ módulos en disposición @@ADOPTED_ORIENTATION@@ sobre @@ADOPTED_OCCUPIED@@ m |
| Acimut / inclinación de partida | @@AZIMUTH@@° / @@TILT@@° |

# Conclusiones

La estructura existente de @@AVAILABLE_LENGTH@@ m × @@AVAILABLE_WIDTH@@ m aloja @@ADOPTED_COUNT@@ módulos de @@MODULE_POWER@@ Wp en disposición @@ADOPTED_ORIENTATION@@, con una potencia pico de **@@ADOPTED_KWP@@ kWp**. Esta potencia, limitada por el área disponible, es el dato de partida de las memorias siguientes.

Queda pendiente la verificación de la inclinación y de la resistencia frente al viento (FV-MC-04); si no se cumpliera, la implantación deberá revisarse a partir de esta memoria.

# Referencias

- FV-MC-01 Estudio del Recurso Solar.
- FV-MC-02 Selección de los Módulos Fotovoltaicos.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Latitud / longitud | @@LATITUDE@@° / @@LONGITUDE@@° |
| Inclinación / acimut | @@TILT@@° / @@AZIMUTH@@° desde el Norte hacia el Este |
| Superficie de la estructura | @@AVAILABLE_LENGTH@@ m × @@AVAILABLE_WIDTH@@ m (@@STRIP_AREA@@ m²) |
| Módulo | @@MODULE_POWER@@ Wp, @@MODULE_SIZE_MM@@ mm |
| Disposición adoptada | @@ADOPTED_OPTION@@: @@ADOPTED_COUNT@@ módulos en disposición @@ADOPTED_ORIENTATION@@, @@ADOPTED_KWP@@ kWp |

## Anexo B - Evidencia gráfica

### Disposición del campo

![Planta campo fv](./assets/planta_campo_fv.png)

### Diagramas y esquemas de cálculo

![Secuencia implantacion](./assets/secuencia_implantacion.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $L$ | Longitud de la estructura | m |
| $W$ | Ancho de la estructura | m |
| $N$ | Cantidad de módulos | - |
| $P_{pico}$ | Potencia pico | kWp |
| $\beta$ | Inclinación | ° |
