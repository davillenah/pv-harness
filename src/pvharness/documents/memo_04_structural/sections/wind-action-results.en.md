## Resultants for the structural engineer

Global loads on the complete array (area @@TOTAL_AREA_ROUNDED@@ m²):

| **Item** | **Strength (W)** | **Equivalent service** |
|---|---|---|
| Self-weight (D) | – | @@DEAD_KN@@ kN (@@DEAD_LINE@@ kN/m of structure) |
| Downward wind (W↓), global | @@DOWN_KN_W@@ kN | @@DOWN_KN@@ kN (@@DOWN_LINE@@ kN/m) |
| Suction wind (W↑), global, obstructed flow | @@UPLIFT_KN_W@@ kN | @@UPLIFT_KN@@ kN (@@UPLIFT_LINE@@ kN/m) |
| Suction wind (W↑), global, clear flow | @@UPLIFT_OPEN_KN_W@@ kN | @@UPLIFT_OPEN_KN@@ kN |
| Horizontal component from normal pressure (most unfavourable case) | @@HORIZONTAL_KN_W@@ kN | @@HORIZONTAL_KN@@ kN |
| Minimum load on the vertical projection (art. 2.1.5) | @@MINIMUM_KN_W@@ kN | @@MINIMUM_KN@@ kN |
| Friction thrust ($C_f = @@FRICTION_COEF@@$, Table 2.4-1, @@FRICTION_SURFACES@@ faces) | @@FRICTION_KN_W@@ kN | @@FRICTION_KN@@ kN |
| Overturning moment per metre of structure | @@OVERTURNING_W@@ kN·m | @@OVERTURNING@@ kN·m |

The overturning moment comes from the difference between the windward and leeward halves in the most unfavourable case (@@MOMENT_CASE@@: $C_{NW} = @@CN_WINDWARD@@$, $C_{NL} = @@CN_LEEWARD@@$), with an equivalent eccentricity of @@ECCENTRICITY@@ m from the axis of the plane.

The global suction (@@UPLIFT_KN@@ kN, service) is compared with the self-weight (@@DEAD_KN@@ kN): the array together with its supports **works in net tension** under wind, and the fixing to the existing structure must balance the difference. The structural engineer must combine the **strength** loads with the combinations of Appendix B of CIRSOC 102-25 (for example, $1.2D + 1.0W$ and $0.9D + 1.0W_{\uparrow}$) and verify both the suction and the downward pressure on the existing structure.

![Global wind uplift against the self-weight of the array](./assets/uplift_vs_weight.png){ width=65% }

::: {custom-style="Anexo"}
Figure 4. Global wind uplift against the self-weight of the array.
:::

> **Note.** The self-weight of the array balances only a fraction of the wind uplift. The difference must be resisted by the anchorage to the existing structure, whose verification is the responsibility of the structural engineer.

## Support reactions

Each module row rests on two continuous rails parallel to the structure axis, located at 1/4 of the module length from each end (the usual clamping zone of manufacturers, ≈ @@RAIL_INSET@@ m from the edge). Each rail has a tributary width of @@TRIBUTARY@@ m. The **strength (W) reactions per rail and per support** are shown for different spacings $s$ of the transverse beams of the existing structure (continuity @@CONTINUITY@@):

| **$s$ [m]** | **Interior suction (zone A) [kN]** | **Edge suction (zone B) [kN]** | **Interior pressure (zone A) [kN]** | **Edge pressure (zone B) [kN]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_REACTIONS@@

The rails are located at ±@@RAIL_HALF_SPACING@@ m from the structure axis, against ±@@HALF_STRUCTURE_WIDTH@@ m available; the part of the modules beyond the rails (@@RAIL_INSET@@ m, equal to 1/4 of their length) is cantilevered, reaching @@OVERHANG@@ m past the edge of the structure.

## Verification against the module capacity

This is the verification deferred in report PV-CR-02. The adopted module (@@MODULE_MODEL@@) reports a rear test load of @@REAR_TEST_PA@@ Pa and a front one of @@FRONT_TEST_PA@@ Pa. According to IEC 61215, with a safety factor of @@SAFETY_FACTOR@@, they are equivalent to design loads of @@REAR_DESIGN_PA@@ Pa and @@FRONT_DESIGN_PA@@ Pa, with clamping in the zone at 1/4 of the length. This interpretation must be confirmed with the manufacturer datasheet.

| **Condition** | **Equivalent service pressure [kPa]** | **Design capacity [kPa]** | **Result** |
|---|---|---|---|
@@ROWS_CHECK@@

@@VERDICT_TEXT@@

![Design suction by zone against the rear design capacity of the module](./assets/capacity_vs_suction.png){ width=75% }

::: {custom-style="Anexo"}
Figure 5. Design suction by zone against the rear design capacity of the module.
:::

## Sensitivity to tilt

| **$\theta$ [°]** | **Global suction [kPa]** | **Global pressure [kPa]** | **Max. local suction [kPa]** | **Max. local pressure [kPa]** |
|:---:|:---:|:---:|:---:|:---:|
@@ROWS_TILT@@

Wind loads tend to grow with tilt. @@TILT_DECISION@@

## Sensitivity to the exposure category

| **Exposure** | **$q_h$ [kN/m²]** |
|:---:|:---:|
@@ROWS_EXPOSURE@@

Category @@EXPOSURE@@ is adopted because the property has large open areas (see site).
