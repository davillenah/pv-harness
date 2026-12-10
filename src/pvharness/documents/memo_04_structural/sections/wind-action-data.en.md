The wind parameters are taken from the CIRSOC 102-25 regulation for the site, and the array geometry comes from the previous reports.

## Array geometry

| **Parameter** | **Value** |
|---|---|
| Array length | @@STRUCTURE_LENGTH@@ m (@@MODULE_COUNT@@ modules in one row) |
| Module arrangement | @@ORIENTATION_DETAIL@@ |
| Plane width along the slope ($W$) | @@CHORD@@ m |
| Projected width in plan | @@PROJECTED_WIDTH@@ m |
| Tilt ($\theta$) | @@TILT@@° towards azimuth @@AZIMUTH@@° (PV-CR-01) |
| Module overhang beyond the structure | @@OVERHANG@@ m per side |
| Structure height | @@STRUCTURE_HEIGHT@@ m (adopted mean height of the module plane: @@MEAN_HEIGHT@@ m) |
| Total module area | @@TOTAL_AREA@@ m² |
| Module weight (@@MODULE_MODEL@@) | @@MODULE_WEIGHT@@ kg |
| Total self-weight (modules + rails and clamps) | @@DEAD_KPA@@ kPa = @@DEAD_KN@@ kN |

## Wind parameters (CIRSOC 102-25)

| **Parameter** | **Value** | **Reference** |
|---|---|---|
| Risk category | @@RISK_CATEGORY@@ | Table 1.14-1, to be confirmed with the client |
| Basic wind speed ($V$) | @@BASIC_SPEED@@ m/s | @@SPEED_SOURCE@@ |
| Exposure category | @@EXPOSURE@@ | @@EXPOSURE_SOURCE@@ |
| Exposure coefficient ($K_z$) | @@KZ@@ | Table 1.13-1, interpolated at $z = @@MEAN_HEIGHT@@$ m |
| Topographic factor ($K_{zt}$) | @@TOPOGRAPHY_FACTOR@@ | @@TOPOGRAPHY_SOURCE@@ |
| Directionality factor ($K_d$) | @@DIRECTIONALITY_FACTOR@@ | Table 1.6-1 |
| Ground elevation factor ($K_e$) | @@ALTITUDE_FACTOR@@ | Table 1.12-1, for @@ALTITUDE@@ m above sea level |
| Gust effect factor ($G$) | @@GUST_FACTOR@@ | Art. 1.9.4 |

The wind speeds of this edition depend on the risk category and give **strength level** pressures, combined with a factor of 1.0. To compare with the service capacities of the equipment, **equivalent service** pressures are also given, equal to the strength ones divided by @@SERVICE_DIVISOR@@. This conversion is an adopted calculation criterion that the responsible professional must accept.

@@SPEED_NOTE@@
