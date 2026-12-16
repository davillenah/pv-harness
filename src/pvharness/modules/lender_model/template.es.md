<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->



# Introducción

La presente memoria dimensiona la deuda que puede tomar la planta con la metodología de financiamiento de proyectos: el servicio de la deuda se ajusta año a año al flujo de caja disponible, de modo que cumpla la cobertura exigida tanto en el caso de producción P50 como en el caso P90. Los términos de la deuda los informa la entidad financiera o el criterio que se indica; los datos económicos y la producción provienen de FV-MC-10 y FV-MC-03.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Costo de inversión | @@CAPEX@@ |
| Costo anual de operación y mantenimiento | @@OPEX@@ |
| Tarifa por kWh | @@TARIFF@@ |
| Relación de producción P90 / P50 de un año | @@P90_RATIO@@ |
| Tasa de interés anual | @@RATE@@ % |
| Plazo de la deuda | @@TENOR@@ años |
| Cobertura mínima objetivo en P50, $DSCR_{50}$ | @@DSCR50@@ |
| Cobertura mínima objetivo en P90, $DSCR_{90}$ | @@DSCR90@@ |
| Apalancamiento máximo | @@GEARING_MAX@@ % |
| Fuente de los términos de la deuda | @@SOURCE@@ |

# Metodología general de cálculo

Donde:

- $E_t$: producción P50 del año $t$, con la degradación de FV-MC-03;
- $r_{90}$: relación entre la producción P90 de un año y la P50;
- $T_t$: tarifa del año $t$, con su escalamiento;
- $O$: costo anual de operación y mantenimiento;
- $CFADS$: flujo de caja disponible para el servicio de la deuda;
- $SD_t$: servicio de la deuda del año $t$, intereses más amortización;
- $i$: tasa de interés anual; $n$: plazo en años.

$$
CFADS_{50,t} = E_t \, T_t - O \qquad CFADS_{90,t} = r_{90} \, E_t \, T_t - O
$$

$$
SD_t = \min\left(\frac{CFADS_{90,t}}{DSCR_{90}}, \frac{CFADS_{50,t}}{DSCR_{50}}\right) \qquad D = \sum_{t=1}^{n} \frac{SD_t}{(1+i)^t}
$$

La deuda $D$ se limita al apalancamiento máximo de la inversión; si ese límite actúa, el servicio se reduce en la misma proporción y la cobertura supera sus objetivos. La cobertura de cada año es $DSCR_t = CFADS_t / SD_t$. El modelo no considera impuestos, reservas de servicio de deuda ni capital de trabajo.

# Desarrollo del cálculo

@@TABLE@@

# Resultados

| Resultado | Valor |
|------------|---------|
| Deuda que admiten los objetivos de cobertura | @@CAPACITY@@ |
| Deuda adoptada | @@DEBT@@ |
| Apalancamiento | @@GEARING@@ % |
| Cobertura mínima en P50 / P90 | @@MIN50@@ / @@MIN90@@ |
| Cobertura media en P50 / P90 | @@MEAN50@@ / @@MEAN90@@ |

# Conclusiones

@@CONCLUSION@@

# Referencias

- Memorias FV-MC-03 (producción) y FV-MC-10 (evaluación económica) de este proyecto.
- Términos de la deuda según la fuente indicada.

# Anexos

## Anexo A - Información de entrada

Los términos de la deuda son datos de entrada del proyecto, con su fuente.
