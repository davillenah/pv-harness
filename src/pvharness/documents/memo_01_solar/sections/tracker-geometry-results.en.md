### Field geometry

| Result | Value |
|---|---|
| Collector width $W$ | @@COLLECTOR_WIDTH@@ m |
| Pitch between axes $p$ | @@PITCH@@ m |
| Ground coverage ratio GCR | @@GCR@@ |
| Modules per tracker row | @@MODULES_PER_ROW@@ |
| Modules per tracker | @@MODULES_PER_TRACKER@@ |
| Trackers per line | @@TRACKERS_PER_LINE@@ |
| Tracker lines | @@LINES@@ |
| Modules in the field | @@MODULE_COUNT@@ |
| Installed power [kWp] (modules of @@MODULE_POWER@@ Wp) | @@DC_POWER@@ |

### Rotation on the design days

| Day | Declination [°] | Solar hour from noon [h] | Ideal rotation [°] | Applied rotation [°] | Surface tilt [°] | Row shade [%] | Backtracking | Limited |
|---|---:|---:|---:|---:|---:|---:|---|---|
@@ROWS_ROTATION@@

### Irradiation on the tracker

Mean daily irradiation of each month on the reference plane of the project and on the tracker, with the same isotropic transposition model:

| Month | Reference plane [kWh/m²·day] | Tracker [kWh/m²·day] | Difference [%] |
|---|---:|---:|---:|
@@ROWS_IRRADIATION@@

The yearly irradiation on the tracker differs by @@GAIN_PCT@@ % from that of the reference plane. It is irradiation on the surface: it includes neither residual diffuse shade nor reflection losses.
