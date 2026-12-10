#### Geometry available for placement

The geometry comes from the design basis (PV-CR-01) and is the same one with which the physical fit measured the fit of each candidate.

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

#### Mounting configurations evaluated

@@ROWS_ORIENTATIONS@@

#### Admissibility requirements

| Requirement | Condition |
| :--- | :--- |
| Commercial availability | Verifiable in @@MARKET@@ |
| @@CHECK_NAME_IEC61215@@ certification | Required |
| @@CHECK_NAME_IEC61730@@ certification | Required |
| Maximum system voltage | Compatible with @@SYSTEM_VOLTAGE@@ V DC |
| Official datasheet | Available |
| Dimensional information | Available |

A candidate is eligible when its commercial availability is verified, it has complete electrical data, it admits the required system voltage, it has at least one admissible geometric configuration and it records no non-compliance. Pending certifications and datasheets must be obtained before purchase.

#### Candidate modules

| ID | Manufacturer | Model | Technology | Power [Wp] | Length [mm] | Width [mm] | Thickness [mm] | Weight [kg] | Efficiency [%] |
|----|------------|---------|------------|---------------:|--------------:|-----------:|-------------:|----------:|---------------:|
@@ROWS_CANDIDATES@@
