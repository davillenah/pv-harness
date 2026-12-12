#### Physical fit measures

The rows, the lateral overhang, the modules per row and the power of each candidate and configuration are not calculated by the selection: they are taken from the measures of the physical fit, which determines them with the available geometry and the plane tilt of PV-CR-01 (maximum number of rows $F_{max} = @@MAX_ROWS@@$ and maximum lateral overhang $v_{max} = @@MAX_OVERHANG@@$ m).

#### Optimum configuration

The optimum configuration of each module, among the measures of the physical fit, is the one that produces the highest installed power:

$$
P_{max} = \max \left( P_p,\; P_l \right)
$$

#### Electrical verification

Maximum cell temperature:

@@CLAUSE_CELL_TEMPERATURE@@

Open-circuit voltage at minimum temperature:

$$ V_{oc,cold} = V_{oc} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{min} - T_{STC})\right] \cdot \left(1 + \frac{m_G}{100}\right) $$

Maximum power voltage at maximum cell temperature, with the coefficient of $V_{mp}$, which datasheets seldom publish: from $P_{mp} = V_{mp} \cdot I_{mp}$, with the maximum power current following the short-circuit current, $\beta_{Vmp} \approx \gamma_{Pmax} - \alpha_{Isc}$ ($\gamma_{Pmax}$ without $\alpha_{Isc}$). It is steeper than that of $V_{oc}$, so the hot voltage is not overstated:

$$ V_{mp,hot} = V_{mp} \cdot \left[1 + \frac{\beta_{Vmp}}{100}(T_{c,max} - T_{STC})\right] $$

$T_{amb,max} = @@AMBIENT_MAX@@$ °C, $T_{min} = @@AMBIENT_MIN@@$ °C, $G = @@IRRADIANCE@@$ W/m², a design current $I_{sc} \cdot @@CURRENT_FACTOR@@$, a reference cell temperature of @@STC_CELL@@ °C, an irradiance margin of @@VOC_MARGIN@@ % on $V_{oc}$ and a mounting temperature rise of @@MOUNTING_RISE@@ °C are adopted.

#### Catalogue mechanical verification

The design load the module carries results from dividing the test load by @@SAFETY_FACTOR@@ (IEC 61215). @@LOAD_BASIS@@

@@LOAD_WARNING@@

#### Selection criterion

Among the eligible candidates the one with the highest maximum installable power is selected and, for equal power, the one with the lowest weight per module.
