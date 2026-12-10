# Introducción

La acción del viento sobre el generador montado sobre el suelo con inclinación fija se calcula con el artículo 4.5.5 del Reglamento CIRSOC 102-2025, y con ella las combinaciones de resistencia del apéndice B. @@SOURCES@@

# Datos de diseño

## Presión dinámica y datos del método

@@TABLE_INPUTS@@

# Metodología general de cálculo

## Condiciones de aplicación

@@TABLE_LIMITS@@

@@SCOPE@@

## Zonas y coeficientes de fuerza y momento

@@ZONES@@ Los coeficientes estáticos (figura 4.5-10) varían linealmente con el logaritmo del área efectiva entre 1 y 500 m²; los dinámicos (figura 4.5-11) dependen de $N_s$ y del área, y se multiplican por $\sqrt{0{,}01/\beta}$ = @@DAMPING_FACTOR@@. @@FREQUENCY_NOTE@@La fuerza normal es $F_n = q_h \cdot GC_{gn} \cdot A$ (ec. 4.5-8) y el momento respecto del centro del panel $M_c = q_h \cdot GC_{gm} \cdot A \cdot L_c$ (ec. 4.5-9); ambos actúan en los dos sentidos.

@@TABLE_COEFFICIENTS@@

# Desarrollo del cálculo

Las combinaciones de resistencia con viento son las del apéndice B del CIRSOC 102-2025, aplicadas normales al plano por unidad de área del plano. @@DEAD@@ @@SNOW@@ La sobrecarga de uso no actúa sobre un generador montado sobre el suelo.

@@TABLE_COMBINATIONS@@

@@SUPPORT@@

Quedan abiertas hasta incorporar su método al harness, cada una con su reglamento y sus datos de catálogo como entradas: la flexión, el corte y la flecha de los perfiles soporte; la tracción en las grapas; y la extracción de los anclajes. La memoria no puede emitirse como definitiva mientras lo estén.

# Resultados

@@MODULE_CHECK@@

# Conclusiones

## Asuntos abiertos del viento y de las combinaciones

@@OPEN_MATTERS@@

@@CONCLUSION@@

# Referencias

- @@REFERENCES@@

# Anexos

Este estudio no tiene anexos.
