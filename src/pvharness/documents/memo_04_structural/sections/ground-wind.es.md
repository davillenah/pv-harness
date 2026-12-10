La acción del viento sobre el generador montado sobre el suelo con inclinación fija se calcula con el artículo 4.5.5 del Reglamento CIRSOC 102-2025. @@SOURCES@@

## Presión dinámica y datos del método

@@TABLE_INPUTS@@

## Condiciones de aplicación

@@TABLE_LIMITS@@

@@SCOPE@@

## Zonas y coeficientes de fuerza y momento

@@ZONES@@ Los coeficientes estáticos (figura 4.5-10) varían linealmente con el logaritmo del área efectiva entre 1 y 500 m²; los dinámicos (figura 4.5-11) dependen de $N_s$ y del área, y se multiplican por $\sqrt{0{,}01/\beta}$ = @@DAMPING_FACTOR@@. @@FREQUENCY_NOTE@@La fuerza normal es $F_n = q_h \cdot GC_{gn} \cdot A$ (ec. 4.5-8) y el momento respecto del centro del panel $M_c = q_h \cdot GC_{gm} \cdot A \cdot L_c$ (ec. 4.5-9); ambos actúan en los dos sentidos.

@@TABLE_COEFFICIENTS@@

@@MODULE_CHECK@@
