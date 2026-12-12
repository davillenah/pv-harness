<!--
Report PV-CR-01: solar resource, climate and solar geometry assessment. A document written with the markers of the
solar resource (SR_), the design basis (DB_), the surface planes (SP_), the layout (AL_) or the trackers (TG_), the
shading studies (SH_, SW_) and the plane losses of the production module (EY_). A part that does not apply to the
installation is replaced by its absent text. The template holds no project data, only markers.
-->

# Purpose and scope

This report sets the solar, thermal and geometric characterisation of the site. It is the meteorological and physical layout basis of the following stages of the engineering: the electrical design (PV-CR-02), the energy production (PV-CR-03) and the structural design (PV-CR-04). It covers:

1. the geographical and climatic characterisation of the site, with the extreme design temperatures;
2. the adopted meteorological data source and its comparison with other databases;
3. the components of the irradiation, their transposition to the array plane and the optimisation of tilt and azimuth;
4. the layout of the array, the spacing between rows and the analysis of shading and obstacles.

# Standards, sources and associated graphic documentation

| **Reference** | **Application** |
|---|---|
| ISO 9060 | Classification of the instruments that measure solar radiation |
| IEC 61724-1 | Photovoltaic system performance: monitoring and indicators |
| Meteorological database | @@SR_DATA_SOURCE@@ (@@SR_DATA_PERIOD@@) |

# Geographical and climatic characterisation of the site

The site, its coordinates, the time zone and the altitude are detailed in the data source and design basis of the resource, further down in this chapter.

@@SR_CLIMATE_TEXT@@

@@SR_CLIMATE_TABLE@@

## Extreme design temperatures

| **Climatic design parameter** | **Symbol** | **Value** | **Unit** | **Use** |
|---|---|---|---|---|
| Minimum design ambient temperature | $T_{amb,min}$ | @@DB_AMBIENT_MIN@@ | °C | Maximum open-circuit voltage of the string (PV-CR-02) |
| Maximum design ambient temperature | $T_{amb,max}$ | @@DB_AMBIENT_MAX@@ | °C | Minimum string voltage and conductors (PV-CR-02) |
| Cold cell temperature | $T_{cell,min}$ | @@DB_COLD_CELL@@ | °C | Maximum effective power (PV-CR-03) |
| Thermal model of the module | - | @@DB_THERMAL_MODEL@@ | - | Cell temperature in PV-CR-02 and PV-CR-03 |
| Basic wind speed | $V$ | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ | m/s | Wind action on the array (PV-CR-04) |

The maximum cell temperature is calculated in PV-CR-02 with the thermal model of the selected module.

## Data source and design basis of the resource

@@SR_DATA@@

# Monthly characterisation of the solar resource

## Calculation methodology of the solar resource

@@SR_METHOD@@

@@SR_RESULTS@@

@@EY_RESOURCE@@

# Solar geometry, azimuth compass and irradiation disc

@@SR_DEVELOPMENT@@

## Surface planes

@@SP_METHOD@@

@@SP_DEVELOPMENT@@

@@SP_RESULTS@@

# Array layout and spacing between rows

@@AL_METHOD@@

@@AL_DEVELOPMENT@@

@@AL_RESULTS@@

@@TG_METHOD@@

@@TG_DEVELOPMENT@@

@@TG_RESULTS@@

# Horizon and nearby shading analysis

@@SH_METHOD@@

@@SH_DEVELOPMENT@@

@@SH_RESULTS@@

@@SW_METHOD@@

@@SW_DEVELOPMENT@@

@@EY_PLANE@@

# Solar resource uncertainty and base yield

The adopted uncertainty of the solar resource is **@@EY_SIG_IRRADIANCE@@ %**, combined in PV-CR-03 with those of the model, the losses and the year-to-year variability. The reference yield of the array plane, according to IEC 61724-1, is $Y_r$ = **@@EY_MEMO_YR@@ kWh/kWp·year**.

# Table of closed outputs to PV-CR-02, PV-CR-03 and PV-CR-04

| **Closed output** | **Adopted value** | **Destination document** |
|---|---|---|
| Design ambient temperatures ($T_{amb,min}$ / $T_{amb,max}$) | @@DB_AMBIENT_MIN@@ °C / @@DB_AMBIENT_MAX@@ °C | PV-CR-02 |
| Annual irradiation on the array plane ($H_{POA}$) | @@SR_POA_ANNUAL@@ kWh/m²·year | PV-CR-03 |
| Incidence angle loss | @@EY_INC_INCIDENCE_LOSS@@ % | PV-CR-03 |
| Annual loss by shade between rows | @@EY_ROW_ANNUAL_LOSS@@ % | PV-CR-03 |
| Solar resource uncertainty ($\sigma_{irr}$) | @@EY_SIG_IRRADIANCE@@ % | PV-CR-03 |
| Mounting geometry ($\beta$ / $\gamma$ / altitude $z$) | @@SR_TILT@@° / @@SR_AZIMUTH@@° / @@SR_ALTITUDE@@ m | PV-CR-04 |

# Conclusions

@@SR_CONCLUSIONS@@

@@AL_CONCLUSIONS@@

@@TG_CONCLUSIONS@@

@@SH_CONCLUSIONS@@

@@SW_CONCLUSIONS@@

# References

@@SR_REFERENCES@@

# Annexes

@@SR_ANNEXES@@
