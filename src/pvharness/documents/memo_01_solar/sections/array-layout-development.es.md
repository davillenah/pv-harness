## Comparación de disposiciones

Se comparan tres disposiciones, con inclinación $\beta = @@TILT@@^\circ$ hacia el acimut de @@AZIMUTH@@°. Las opciones A y B emplean el módulo adoptado en FV-MC-02; la opción C se incluye como referencia con un módulo de menor formato.

| **Op.** | **Módulo** | **Disposición** | **N°** | **kWp** | **Ancho proyectado [m]** | **Vuelo por lado [m]** | **Área módulos [m²]** | **Efic. [%]** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
@@ROWS_OPTIONS@@

- **Opción A (apaisada):** presenta un vuelo de @@LANDSCAPE_OVERHANG@@ m por lado sobre el ancho de @@AVAILABLE_WIDTH@@ m, con la menor superficie expuesta al viento, y alcanza el @@LANDSCAPE_SHARE_PCT@@ % de la potencia de la opción B.
- **Opción B (vertical):** presenta un vuelo de @@PORTRAIT_OVERHANG@@ m por lado.
- **Opción C (vertical, módulo menor):** vuelo de @@REFERENCE_OVERHANG@@ m por lado y @@REFERENCE_KWP@@ kWp.

![@@CLAUSE_PLAN_CAPTION@@](./assets/pv_field_plan.png){ width=90% }

::: {custom-style="Anexo"}
Figura 2. @@CLAUSE_PLAN_CAPTION@@.
:::

> **Nota.** El vuelo lateral corresponde al módulo en posición @@ADOPTED_ORIENTATION@@ sobre @@CLAUSE_WIDTH_BASIS@@. @@CLAUSE_WIND_EDGES@@

## Disposición adoptada

Se adopta la **Opción @@ADOPTED_OPTION@@**, correspondiente a la disposición que instala más potencia con el módulo adoptado en FV-MC-02: @@ADOPTED_COUNT@@ módulos de @@MODULE_POWER@@ Wp en disposición @@ADOPTED_ORIENTATION@@, **@@ADOPTED_KWP@@ kWp**@@CLAUSE_ADOPTED_SCOPE@@.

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

@@CLAUSE_WIND_OVERHANG@@

## Áreas de implantación

@@TABLE_AREAS@@
