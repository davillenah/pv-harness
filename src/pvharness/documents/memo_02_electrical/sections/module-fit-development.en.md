#### Transverse rows and lateral overhang

The transverse side $a_t$ is $L_m$ in Portrait and $W_m$ in Landscape; the longitudinal side $a_l$ is the other one. The number of rows admitted by the available width is determined with the horizontal projection of the transverse side, allowing the maximum lateral overhang adopted.

@@CLAUSE_ROW_METHOD@@

$$
F = \min \left( F_{max},\; \left\lfloor \frac{W_{disp} + 2\,v_{max} + g}{a_t \cos\beta + g} \right\rfloor \right)
$$

The resulting lateral overhang per side is:

$$
v = \max \left( 0,\; \frac{F\,a_t \cos\beta + (F-1)\,g - W_{disp}}{2} \right)
$$

When $F = 0$ the configuration is not admissible. For this project $F_{max} = @@MAX_ROWS@@$ and $v_{max} = @@MAX_OVERHANG@@$ m are adopted.

#### Number of modules and installable power

The row is divided into rail segments separated by expansion breaks and maintenance passages. The length occupied by a row of $n$ modules is:

$$
L_{oc}(n) = n\,a_l + (n-1)\,g + n_c\,(g_c - g) + n_p\,(w_p - g)
$$

where $g_c$ is the gap at the break and $w_p$ the passage width. The modules per row are the largest $n$ that keeps the clearance at both ends, and the total number is:

$$
N = F \cdot \left( \max \{ n : L_{oc}(n) \le L_{disp} - 2\,h_{min} \} - N_r \right)
$$

The power of each combination is $P = N \cdot P_{STC} / 1000$ in kWp.
