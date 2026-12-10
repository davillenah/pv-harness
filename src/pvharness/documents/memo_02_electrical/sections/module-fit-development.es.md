#### Filas transversales y vuelo lateral

El lado transversal $a_t$ es $L_m$ en Portrait y $W_m$ en Landscape; el lado longitudinal $a_l$ es el restante. La cantidad de filas que admite el ancho disponible se determina con la proyección horizontal del lado transversal, permitiendo el vuelo lateral máximo adoptado.

@@CLAUSE_ROW_METHOD@@

$$
F = \min \left( F_{max},\; \left\lfloor \frac{W_{disp} + 2\,v_{max} + g}{a_t \cos\beta + g} \right\rfloor \right)
$$

El vuelo lateral resultante por lado es:

$$
v = \max \left( 0,\; \frac{F\,a_t \cos\beta + (F-1)\,g - W_{disp}}{2} \right)
$$

Cuando $F = 0$ la configuración no es admisible. Para este proyecto se adopta $F_{max} = @@MAX_ROWS@@$ y $v_{max} = @@MAX_OVERHANG@@$ m.

#### Cantidad de módulos y potencia instalable

La fila se divide en tramos de riel separados por cortes de dilatación y pasos de mantenimiento. La longitud ocupada por una fila de $n$ módulos es:

$$
L_{oc}(n) = n\,a_l + (n-1)\,g + n_c\,(g_c - g) + n_p\,(w_p - g)
$$

donde $g_c$ es la separación en el corte y $w_p$ el ancho del paso. Los módulos por fila resultan del mayor $n$ que respeta la holgura en ambos extremos, y la cantidad total es:

$$
N = F \cdot \left( \max \{ n : L_{oc}(n) \le L_{disp} - 2\,h_{min} \} - N_r \right)
$$

La potencia de cada combinación es $P = N \cdot P_{STC} / 1000$ en kWp.
