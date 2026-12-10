El terreno es plano y el eje horizontal. La relación de cobertura del terreno es el cociente entre el ancho del colector y el paso entre ejes:

$$ GCR = \frac{W}{p} $$

El giro que apunta el módulo al sol, positivo en sentido horario visto desde el extremo del eje (con un eje de azimut 180° un giro positivo mira al oeste), es el de Marion y Dobos (NREL/TP-6A20-58891):

$$ R = \tan^{-1}\left[\tan\theta_z \, \sin(\gamma_s - \gamma_a)\right] $$

donde $\theta_z$ es el cenit solar, $\gamma_s$ el azimut solar y $\gamma_a$ el azimut del eje. Con backtracking, cuando $\cos R < GCR$ el giro se reduce a:

$$ R_{bt} = R - \mathrm{sgn}(R)\,\cos^{-1}\left(\frac{\cos R}{GCR}\right) $$

según la implementación de Anderson y Mikofski (NREL/TP-5K00-76626). El giro aplicado se limita a $\pm @@MAX_ROTATION@@$°.
