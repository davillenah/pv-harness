The wind action on the ground mounted fixed tilt array is calculated with article 4.5.5 of the CIRSOC 102-2025 regulation. @@SOURCES@@

## Velocity pressure and data of the method

@@TABLE_INPUTS@@

## Conditions of application

@@TABLE_LIMITS@@

@@SCOPE@@

## Zones and force and moment coefficients

@@ZONES@@ The static coefficients (figure 4.5-10) vary linearly with the logarithm of the effective area between 1 and 500 m²; the dynamic ones (figure 4.5-11) depend on $N_s$ and on the area, and are multiplied by $\sqrt{0.01/\beta}$ = @@DAMPING_FACTOR@@. @@FREQUENCY_NOTE@@The normal force is $F_n = q_h \cdot GC_{gn} \cdot A$ (eq. 4.5-8) and the moment about the centre of the panel $M_c = q_h \cdot GC_{gm} \cdot A \cdot L_c$ (eq. 4.5-9); both act in either direction.

@@TABLE_COEFFICIENTS@@

@@MODULE_CHECK@@
