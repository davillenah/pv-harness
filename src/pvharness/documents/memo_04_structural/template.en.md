<!--
Report PV-CR-04: structural design, wind and snow loads and site conditions. A document written with the markers of
the wind action (WA_), the site loads and foundations (SL_), the design basis (DB_), the solar resource (SR_) and the
module selection (MS_). A part that does not apply to the mounting is replaced by its absent text. The template holds
no project data, only markers.
-->

# 1. Purpose and scope

This report sets the load analysis and the checks of the support system of the photovoltaic modules, of their fasteners and of the structure or ground that receives them. It takes as closed data the mounting geometry of PV-CR-01 and the dimensions, weight and test loads of the module selected in PV-CR-02. It covers:

1. the permanent loads of the module and of the support structure;
2. the wind action on the array, by zones, with the design pressures and suctions;
3. the snow load, the soil conditions, corrosion and the foundations;
4. the checks of the capacity of the module and of the supports, and the mechanical installation criteria.

# 2. Standards and associated documents

The codes applied are those of the country of the site, as cited in each section and in the references. The test loads of the module are taken from its IEC 61215 certification.

# 3. Closed input data

| **Input parameter** | **Origin** | **Adopted value** |
|---|---|---|
| Tilt and azimuth of the plane ($\beta$ / $\gamma$) | PV-CR-01 | @@SR_TILT@@° / @@SR_AZIMUTH@@° |
| Altitude of the site ($z$) | PV-CR-01 | @@SR_ALTITUDE@@ m |
| Selected module | PV-CR-02 | @@MS_SELECTED_BRAND@@ @@MS_SELECTED_MODEL@@ |
| Number of modules and arrangement | PV-CR-02 | @@MS_SELECTED_COUNT@@ u (@@MS_SELECTED_CONFIGURATION@@) |
| Module dimensions ($L \times B \times e$) | PV-CR-02 | @@MS_SELECTED_LENGTH@@ × @@MS_SELECTED_WIDTH@@ × @@MS_SELECTED_THICKNESS@@ mm |
| Unit weight of the module ($W_{mod}$) | PV-CR-02 | @@MS_SELECTED_WEIGHT@@ kg |
| Design loads of the module, front / rear | Design basis | @@DB_DESIGN_LOAD_FRONT@@ Pa / @@DB_DESIGN_LOAD_REAR@@ Pa |

# 4. Support structure and receiving surface

| **Constructive parameter** | **Specification** |
|---|---|
| Mounting type | @@DB_MOUNTING_TYPE@@ |
| Available surface (length × width) | @@DB_AVAILABLE_LENGTH@@ m × @@DB_AVAILABLE_WIDTH@@ m |
| Gap between modules | @@DB_MODULE_GAP_MM@@ mm |
| Maximum length of a rail segment | @@DB_RAIL_SEGMENT_MAX@@ m |
| Expansion joint between segments | @@DB_EXPANSION_GAP_MM@@ mm |

# 5. Wind action

@@WA_DATA@@

@@WA_METHOD@@

@@WA_DEVELOPMENT@@

@@WA_RESULTS@@

@@WA_RECOMMENDATIONS@@

# 6. Snow, foundations and site conditions

@@SL_DATA@@

@@SL_METHOD@@

@@SL_DEVELOPMENT@@

@@SL_RESULTS@@

# 7. Load combinations and check of the support structure

They stay open until their method is added to the harness, each one with its code and its catalogue data as inputs: the limit state combinations of the permanent, wind and snow loads; bending, shear and deflection of the support profiles; tension in the clamps; pull-out of the anchors; overturning and sliding stability of the ballast; and the additional load on the existing roof. The report cannot be issued as final while they stay open.

# 8. Conclusions and mechanical installation specifications

@@WA_CONCLUSIONS@@

@@SL_CONCLUSIONS@@

General mechanical installation criteria:

1. **Galvanic insulation.** Insulating gaskets and stainless fasteners are placed between different metals (aluminium and steel), according to the manufacturer of the structure.
2. **Thermal expansion.** Continuous profiles are cut into segments with the expansion joint stated in section 4, keeping the continuity of the electrical strings.
3. **Tightening torque.** Bolts and clamps are tightened with a calibrated torque wrench to the torque stated by the manufacturer, and each joint is marked for visual control.

# 9. References

@@WA_REFERENCES@@

@@SL_REFERENCES@@

# Annexes

@@WA_ANNEXES@@
