# Introduction

This report fixes the design basis of the project: the structure available to place the generator and the conditions the later studies must meet. It calculates nothing: it validates the data and makes them available to each report.

# Design data

## Available structure

| Parameter | Value |
|---|---|
| Usable length available | @@AVAILABLE_LENGTH@@ m |
| Usable width available | @@AVAILABLE_WIDTH@@ m |
| Type of installation | @@MOUNTING_TYPE@@ |
| Gap between modules | @@MODULE_GAP_MM@@ mm |
| Maximum lateral overhang per side | @@MAX_OVERHANG@@ m |
| Maximum number of transverse rows | @@MAX_ROWS@@ |
| Modules removed by hand | @@MANUAL_REMOVED_MODULES@@ |
| Minimum clearance at each end | @@END_CLEARANCE_MIN@@ m |
| Maximum length of each rail segment | @@RAIL_SEGMENT_MAX@@ m |
| Gap at an expansion break | @@EXPANSION_GAP_MM@@ mm |
| Maintenance walkways | @@WALKWAY_COUNT@@ of @@WALKWAY_WIDTH@@ m |

@@ROW_SPACING@@

## Design conditions

| Parameter | Value |
|---|---|
| Maximum ambient temperature | @@AMBIENT_MAX@@ °C |
| Minimum ambient temperature | @@AMBIENT_MIN@@ °C |
| Design irradiance | @@IRRADIANCE@@ W/m² |
| Peak irradiance | @@PEAK_IRRADIANCE@@ W/m² |
| Design current factor | @@CURRENT_FACTOR@@ |
| Cold cell temperature | @@COLD_CELL@@ °C |
| System voltage | @@SYSTEM_VOLTAGE@@ V DC |
| Alternative voltage | @@ALT_VOLTAGE@@ V DC |
| Load safety factor | @@SAFETY_FACTOR@@ |
| Irradiance margin on $V_{oc}$ | @@VOC_MARGIN@@ % |
| Equipment voltage limit | @@EQUIPMENT_LIMIT@@ V |
| Front and rear design loads | @@DESIGN_LOAD_FRONT@@ Pa and @@DESIGN_LOAD_REAR@@ Pa |
| Cell temperature model | @@THERMAL_MODEL@@ |
| Design wind speed over the modules | @@WIND_SPEED@@ m/s |
| Mounting temperature rise | @@MOUNTING_RISE@@ °C |
| NMOT test conditions | @@NMOT_AMBIENT@@ °C and @@NMOT_IRRADIANCE@@ W/m² |
| Reference cell temperature | @@STC_CELL@@ °C |

## Load and grid

| Parameter | Value |
|---|---|
| Country | @@COUNTRY@@ |
| Load | @@LOAD_NAME@@, @@LOAD_POWER@@ kW |
| Grid line voltage | @@LINE_VOLTAGE@@ V |

Connection requirement: @@GRID_REQUIREMENT@@. Specification: @@GRID_SPEC@@.

# General calculation methodology

This report applies no calculation method. Each datum is validated against its admissible range and published unchanged; the studies that use it (module selection, layout, wind, shading, electrical design) read it from here and do not repeat it.

# Calculation

There is no calculation: the values of the design data section are those the later reports receive.

# Results

The structure data and the design conditions are published as the common bases of the project.

# Conclusions

A change of these data forces the reports that read them to be calculated again, in the order of their dependencies.

# References

- Data supplied by the project.

# Annexes

## Annex A - Input data

The input data are those of the design data section.
