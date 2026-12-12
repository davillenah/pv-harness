#### Medidas de ajuste físico

Las filas, el vuelo lateral, los módulos por fila y la potencia de cada candidato y configuración no se calculan en la selección: se toman de las medidas del ajuste físico, que las determina con la geometría disponible y la inclinación del plano de FV-MC-01 (cantidad máxima de filas $F_{max} = @@MAX_ROWS@@$ y vuelo lateral máximo $v_{max} = @@MAX_OVERHANG@@$ m).

#### Configuración óptima

La configuración óptima de cada módulo, entre las medidas del ajuste físico, es la que produce la mayor potencia instalada:

$$
P_{max} = \max \left( P_p,\; P_l \right)
$$

#### Verificación eléctrica

Temperatura de celda máxima:

@@CLAUSE_CELL_TEMPERATURE@@

Tensión de circuito abierto a temperatura mínima:

$$ V_{oc,frío} = V_{oc} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{mín} - T_{STC})\right] \cdot \left(1 + \frac{m_G}{100}\right) $$

Tensión de máxima potencia a temperatura de celda máxima, con el coeficiente de $V_{mp}$, que las hojas de datos rara vez publican: de $P_{mp} = V_{mp} \cdot I_{mp}$, con la corriente de máxima potencia siguiendo a la de cortocircuito, $\beta_{Vmp} \approx \gamma_{Pmax} - \alpha_{Isc}$ (sin $\alpha_{Isc}$ se toma $\gamma_{Pmax}$). Es más pronunciado que el de $V_{oc}$, por lo que no sobrestima la tensión en caliente:

$$ V_{mp,caliente} = V_{mp} \cdot \left[1 + \frac{\beta_{Vmp}}{100}(T_{c,max} - T_{STC})\right] $$

Se adoptan $T_{amb,max} = @@AMBIENT_MAX@@$ °C, $T_{mín} = @@AMBIENT_MIN@@$ °C, $G = @@IRRADIANCE@@$ W/m², una corriente de diseño $I_{sc} \cdot @@CURRENT_FACTOR@@$, una temperatura de celda de referencia de @@STC_CELL@@ °C, un margen de @@VOC_MARGIN@@ % sobre $V_{oc}$ por irradiancia y un sobrecalentamiento por el montaje de @@MOUNTING_RISE@@ °C.

#### Verificación mecánica de catálogo

La carga de diseño equivalente que soporta el módulo resulta de dividir la carga de ensayo por @@SAFETY_FACTOR@@ (IEC 61215). @@LOAD_BASIS@@

@@LOAD_WARNING@@

#### Criterio de selección

Entre los candidatos elegibles se selecciona el de mayor potencia máxima instalable y, a igual potencia, el de menor peso por módulo.
