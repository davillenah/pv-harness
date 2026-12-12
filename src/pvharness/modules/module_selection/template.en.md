# Introduction

The purpose of this report is to select the photovoltaic module, among the candidates whose physical fit @@CLAUSE_FIT_TARGET@@ was modelled in report PV-CR-02, and the mounting configuration that maximizes the photovoltaic power installed on the area available to the project.

For the fit measures of PV-CR-02 there are @@CANDIDATE_COUNT@@ module models; from each one the number of modules and the power in kWp it admits in every configuration are taken. The choice is completed with the electrical and mechanical admissibility verification, and the report names the selected module.

# Design data

## Geometry available for placement

The geometry comes from the design basis (PV-CR-01) and is the same one with which PV-CR-02 measured the fit of each candidate.

| Parameter | Value |
|------------|---------|
| Available usable length | @@AVAILABLE_LENGTH@@ m |
| Available usable width | @@AVAILABLE_WIDTH@@ m |
| Type of placement | @@MOUNTING_TYPE@@ |
| Gap between modules | @@MODULE_GAP_MM@@ mm |
| Plane tilt (PV-CR-01) | @@TILT@@° |
| Maximum lateral overhang admitted per side | @@MAX_OVERHANG@@ m |
| Maximum number of transverse rows | @@MAX_ROWS@@ |
| Minimum clearance at each end | @@END_CLEARANCE_MIN@@ m |
| Maximum length of each rail segment | @@RAIL_SEGMENT_MAX@@ m |
| Gap at an expansion break | @@EXPANSION_GAP_MM@@ mm |
| Maintenance passages | @@WALKWAY_COUNT@@ of @@WALKWAY_WIDTH@@ m |
| Modules removed manually | @@MANUAL_REMOVED_MODULES@@ |

## Mounting configurations evaluated

@@ROWS_ORIENTATIONS@@

## Admissibility requirements

| Requirement | Condition |
| :--- | :--- |
| Commercial availability | Verifiable in @@MARKET@@ |
| @@CHECK_NAME_IEC61215@@ certification | Required |
| @@CHECK_NAME_IEC61730@@ certification | Required |
| Maximum system voltage | Compatible with @@SYSTEM_VOLTAGE@@ V DC |
| Official datasheet | Available |
| Dimensional information | Available |

A candidate is eligible when its commercial availability is verified, it has complete electrical data, it admits the required system voltage, it has at least one admissible geometric configuration and it records no non-compliance. Pending certifications and datasheets must be obtained before purchase.

## Candidate modules

| ID | Manufacturer | Model | Technology | Power [Wp] | Length [mm] | Width [mm] | Thickness [mm] | Weight [kg] | Efficiency [%] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|---------------:|
@@ROWS_CANDIDATES@@

# General calculation methodology

## Variables used

| Symbol | Description | Unit |
|----------|-------------|---------|
| $L_{disp}$ | Available length | m |
| $W_{disp}$ | Available width | m |
| $L_m$ | Module length | m |
| $W_m$ | Module width | m |
| $g$ | Gap between modules | m |
| $\beta$ | Tilt of the module plane | ° |
| $a_t$ | Transverse side of the module | m |
| $a_l$ | Longitudinal side of the module | m |
| $F$ | Number of transverse rows | - |
| $F_{max}$ | Maximum number of transverse rows | - |
| $v$ | Lateral overhang per side | m |
| $v_{max}$ | Maximum lateral overhang admitted per side | m |
| $N$ | Number of modules | - |
| $N_r$ | Modules removed manually | - |
| $L_{oc}$ | Length occupied by the row | m |
| $h_{min}$ | Minimum clearance at each end | m |
| $n_c$, $n_p$ | Expansion breaks and maintenance passages | - |
| $P_{STC}$ | Rated module power | Wp |
| $P_p$, $P_l$ | Installed power in Portrait and Landscape | kWp |
| $P_{max}$ | Maximum installable power | kWp |

# Calculation

## Physical fit measures

The rows, the lateral overhang, the modules per row and the power of each candidate and configuration are not calculated in this report: they are taken from the measures of PV-CR-02, which determines them with the available geometry and the plane tilt of PV-CR-01 (maximum number of rows $F_{max} = @@MAX_ROWS@@$ and maximum lateral overhang $v_{max} = @@MAX_OVERHANG@@$ m).

## Optimum configuration

The optimum configuration of each module, among the measures of PV-CR-02, is the one that produces the highest installed power:

$$
P_{max} = \max \left( P_p,\; P_l \right)
$$

## Electrical verification

Maximum cell temperature:

@@CLAUSE_CELL_TEMPERATURE@@

Open-circuit voltage at minimum temperature:

$$ V_{oc,cold} = V_{oc} \cdot \left[1 + \frac{\beta_{Voc}}{100}(T_{min} - T_{STC})\right] \cdot \left(1 + \frac{m_G}{100}\right) $$

Maximum power voltage at maximum cell temperature, with the coefficient of $V_{mp}$, which datasheets seldom publish: from $P_{mp} = V_{mp} \cdot I_{mp}$, with the maximum power current following the short-circuit current, $\beta_{Vmp} \approx \gamma_{Pmax} - \alpha_{Isc}$ ($\gamma_{Pmax}$ without $\alpha_{Isc}$). It is steeper than that of $V_{oc}$, so the hot voltage is not overstated:

$$ V_{mp,hot} = V_{mp} \cdot \left[1 + \frac{\beta_{Vmp}}{100}(T_{c,max} - T_{STC})\right] $$

$T_{amb,max} = @@AMBIENT_MAX@@$ °C, $T_{min} = @@AMBIENT_MIN@@$ °C, $G = @@IRRADIANCE@@$ W/m², a design current $I_{sc} \cdot @@CURRENT_FACTOR@@$, a reference cell temperature of @@STC_CELL@@ °C, an irradiance margin of @@VOC_MARGIN@@ % on $V_{oc}$ and a mounting temperature rise of @@MOUNTING_RISE@@ °C are adopted.

## Catalogue mechanical verification

The design load the module carries results from dividing the test load by @@SAFETY_FACTOR@@ (IEC 61215). @@LOAD_BASIS@@

@@LOAD_WARNING@@

## Selection criterion

Among the eligible candidates the one with the highest maximum installable power is selected and, for equal power, the one with the lowest weight per module.

# Results

## Number of modules and power per candidate (PV-CR-02)

@@HEAD_INDIVIDUAL@@
@@ROWS_INDIVIDUAL@@

| ID | Configuration | Rows | Projected width [m] | Overhang per side [m] | Occupied length [m] | Admissible |
|------|------|------:|------:|------:|------:|------|
@@ROWS_GEOMETRY@@

## Admissibility

| ID | Availability | IEC 61215 | IEC 61730 | Datasheet | Max. voltage [V] | Electrical data | Eligible |
|------|------|------|------|------|------:|------|------|
@@ROWS_ADMISSIBILITY@@

## Electrical verification of the candidates

| ID | Voc STC [V] | Vmp STC [V] | Isc [A] | Max. cell T [°C] | Voc at Tmin [V] | Vmp at max. cell T [V] | Design Isc [A] | Max. modules/string at @@SYSTEM_VOLTAGE@@ V | Max. modules/string at @@ALT_VOLTAGE@@ V |
|------|------:|------:|------:|------:|------:|------:|------:|------:|------:|
@@ROWS_ELECTRICAL@@

## Mechanical verification of the candidates

| ID | Weight [kg] | Weight per unit area [kPa] | Reported test load [Pa] | Front design capacity [Pa] | Rear design capacity [Pa] |
|------|------:|------:|------|------:|------:|
@@ROWS_MECHANICAL@@

## Safety, degradation and warranty of the candidates

| ID | IEC 61730 class | Bypass diodes | First-year degradation [%] | Annual degradation [%] | Product warranty [years] | Power warranty [years] |
|------|------|------:|------:|------:|------:|------:|
@@ROWS_SAFETY@@

## Ranking of alternatives

| Ranking | ID | Optimum configuration | Number of modules | Maximum installable power [kWp] | Weight per module [kg] | Eligible |
|---------:|------|------|------:|------:|------:|------|
@@ROWS_RANKING@@

# Conclusions

## Justification of the selection

The adopted alternative has the highest installable photovoltaic power among the eligible candidates, @@SELECTED_KWP@@ kWp in @@SELECTED_CONFIGURATION@@ configuration.

Number of eligible alternatives that reach that same power: @@TIE_COUNT@@. Among them, the criterion of lowest weight per module selects @@SELECTED_ID@@ with @@SELECTED_WEIGHT@@ kg.

## Adopted parameters

The following values are the input data of the later reports.

| Parameter | Value |
|-----------|--------|
| ID | @@SELECTED_ID@@ |
| Manufacturer | @@SELECTED_BRAND@@ |
| Model | @@SELECTED_MODEL@@ |
| Cell technology | @@SELECTED_TECHNOLOGY@@ |
| Rated power [Wp] | @@SELECTED_POWER@@ |
| Length [mm] | @@SELECTED_LENGTH@@ |
| Width [mm] | @@SELECTED_WIDTH@@ |
| Thickness [mm] | @@SELECTED_THICKNESS@@ |
| Weight [kg] | @@SELECTED_WEIGHT@@ |
| Efficiency [%] | @@SELECTED_EFFICIENCY@@ |
| Adopted configuration | @@SELECTED_CONFIGURATION@@ |
| Maximum number of modules | @@SELECTED_COUNT@@ |
| Installed photovoltaic power [kWp] | @@SELECTED_KWP@@ |
| Use of the available length [%] | @@SELECTED_USE_PCT@@ |
| Lateral overhang per side [m] | @@SELECTED_OVERHANG@@ |
| Free length at each end [m] | @@SELECTED_END_CLEARANCE@@ |
| @@CLAUSE_REMOVED_LABEL@@ | @@REMOVED_MODULES@@ |
| Rail segments | @@SELECTED_SEGMENTS@@ |
| Expansion breaks | @@SELECTED_BREAKS@@ |
| Maintenance passages | @@SELECTED_WALKWAYS@@ |

The use is the ratio between the length occupied by the module row and the available length.

# References

@@LIST_STANDARDS@@
- Official datasheets of the manufacturers evaluated.
- Technical and commercial documentation used in the survey of alternatives.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Available usable length | @@AVAILABLE_LENGTH@@ m |
| Available usable width | @@AVAILABLE_WIDTH@@ m |
| Plane tilt | @@TILT@@° |
| System voltage | @@SYSTEM_VOLTAGE@@ V DC |
| Design ambient temperatures | @@AMBIENT_MIN@@ °C to @@AMBIENT_MAX@@ °C |
| Design irradiance | @@IRRADIANCE@@ W/m² |

## Annex B - Graphic evidence

![Mounting configurations](./assets/mounting_configurations.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Cross-section of the mounting configurations of the selected module on the available width.
:::

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $F$ | Number of transverse rows | - |
| $v$ | Lateral overhang per side | m |
| $L_{oc}$ | Length occupied by the row | m |
| $N$ | Number of modules | - |
| $P_{max}$ | Maximum installable power | kWp |

## Annex D - Sources of the evaluated modules

@@LIST_SOURCES@@

Before purchase, the official datasheet and the dimensional drawing issued by the manufacturer must be added for each alternative.
