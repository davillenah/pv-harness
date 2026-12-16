<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->


# Introducción

La presente memoria verifica que la red en el punto de conexión admite la potencia del sistema fotovoltaico: calcula la potencia de cortocircuito de la red, la relación de cortocircuito respecto de la potencia de los inversores y el aumento de tensión que produce la exportación. Los datos de la red los informa la distribuidora; los límites, la normativa o el criterio que se indica.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Tensión de línea en el punto de conexión, $U$ | @@VOLTAGE@@ V |
| Potencia nominal de los inversores, $P_n$ | @@RATED_KW@@ kW |
| Potencia exportada considerada, $P$ | @@EXPORT_KW@@ kW (@@EXPORT_BASIS@@) |
| Corriente de cortocircuito de la red, $I_k$ | @@IK@@ kA |
| Relación X/R de la red | @@XR@@ |
| Fuente de los datos de la red | @@NETWORK_SOURCE@@ |
| Factor de potencia de operación | @@PF@@, @@MODE@@ |
| Aumento de tensión admisible | @@RISE_LIMIT@@ % |
| Relación de cortocircuito mínima | @@MIN_RATIO@@ |
| Fuente de los límites | @@LIMITS_SOURCE@@ |

# Metodología general de cálculo

La red vista desde el punto de conexión se representa por una fuente con su impedancia de cortocircuito. Donde:

- $S_k$: potencia de cortocircuito de la red, en MVA;
- $Z$, $R$, $X$: impedancia, resistencia y reactancia de la red, en Ω;
- $\psi$: ángulo de la impedancia, con $\tan\psi = X/R$;
- $Q$: potencia reactiva de los inversores, negativa cuando absorben;
- $SCR$: relación de cortocircuito.

$$
S_k = \sqrt{3} \, U \, I_k \qquad Z = \frac{U^2}{S_k} \qquad R = Z \cos\psi \qquad X = Z \sin\psi
$$

$$
SCR = \frac{S_k}{P_n} \qquad \Delta u = \frac{R \, P + X \, Q}{U^2} \cdot 100
$$

La expresión del aumento de tensión es la aproximación de primer orden en régimen permanente; el aumento en el alimentador propio entre los inversores y el punto de conexión se verifica en FV-MC-02.

# Desarrollo del cálculo

| Magnitud | Valor |
|------------|---------|
| Potencia de cortocircuito, $S_k$ | @@SK@@ MVA |
| Resistencia de la red, $R$ | @@R@@ Ω |
| Reactancia de la red, $X$ | @@X@@ Ω |
| Potencia reactiva, $Q$ | @@Q@@ kvar |

# Resultados

| Verificación | Valor | Límite |
|------------|---------|---------|
| Relación de cortocircuito, $SCR$ | @@RATIO@@ | @@MIN_RATIO@@ |
| Aumento de tensión, $\Delta u$ | @@RISE@@ % | @@RISE_LIMIT@@ % |

# Conclusiones

@@RISE_VERDICT@@ @@RATIO_VERDICT@@ La conexión queda sujeta a la aprobación de la distribuidora, que puede exigir estudios adicionales.

# Referencias

- Datos de la red informados por la distribuidora, según se indica.
- Memoria de cálculo FV-MC-02 de este proyecto.

# Anexos

## Anexo A - Información de entrada

Los datos de la red y los límites son datos de entrada del proyecto, con su fuente.
