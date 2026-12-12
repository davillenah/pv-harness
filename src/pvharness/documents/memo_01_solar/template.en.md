<!--
Report PV-CR-01: solar resource, climate and solar geometry assessment. A document written with the markers of the
solar resource (SR_), the design basis (DB_), the surface planes (SP_), the layout (AL_) or the trackers (TG_), the
shading studies (SH_, SW_) and the plane losses of the production module (EY_). A part that does not apply to the
installation is replaced by its absent text. The template holds no project data, only markers.
-->

# Purpose and scope

This report sets the solar, thermal and geometric characterisation of the site. It is the meteorological and physical layout basis of the following stages of the engineering: the electrical design (PV-CR-02), the energy production (PV-CR-03) and the structural design (PV-CR-04). It covers:

1. the geographical and climatic characterisation of the site, with the extreme design temperatures;
2. the adopted meteorological data source;
3. the components of the irradiation, their transposition to the array plane and the optimisation of tilt and azimuth;
4. the layout of the array, the spacing between rows and the analysis of shading and obstacles.

# Standards and sources

| **Reference** | **Application** |
|---|---|
| Peel, Finlayson and McMahon (2007) | Köppen-Geiger climate classification |
| Spencer (1971) | Equation of time |
| Souka and Safwat (1966), ASHRAE model | Incidence angle modifier |
| IEC 61724-1 | Photovoltaic system performance: monitoring and indicators |
| Meteorological database | @@SR_CLAUSE_SOURCE_ANNEX@@ |

# Geographical and climatic characterisation of the site

@@SR_DATA@@

## Climate classification

@@SR_CLIMATE_TEXT@@

@@SR_CLIMATE_TABLE@@

## Extreme design temperatures

| **Climatic design parameter** | **Symbol** | **Value** | **Unit** | **Use** |
|---|---|---|---|---|
| Minimum design ambient temperature | $T_{amb,min}$ | @@DB_AMBIENT_MIN@@ | °C | Maximum open-circuit voltage of the module series (PV-CR-02) |
| Maximum design ambient temperature | $T_{amb,max}$ | @@DB_AMBIENT_MAX@@ | °C | Minimum series voltage and conductors (PV-CR-02) |
| Cold cell temperature | $T_{cell,min}$ | @@DB_COLD_CELL@@ | °C | Maximum effective power (PV-CR-03) |
| Thermal model of the module | - | @@DB_THERMAL_MODEL@@ | - | Cell temperature in PV-CR-02 and PV-CR-03 |
| Basic wind speed | $V$ | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ | m/s | Wind action on the array (PV-CR-04) |

The cold cell temperature $T_{cell,min}$ is an input of the design basis: it corresponds to the peak irradiance of @@DB_PEAK_IRRADIANCE@@ W/m² with cold air, which is why it is higher than $T_{amb,min}$, given without irradiance.

With the NMOT model, the maximum cell temperature is the maximum ambient one plus the heating by the irradiance, measured in the NMOT test of the module, and the rise of the mounting:

$$ T_{cell,max} = T_{amb,max} + \frac{NMOT - T_{NMOT}}{G_{NMOT}} \cdot G + \Delta T_{mount} $$

Where:

- $T_{cell,max}$: maximum cell temperature, in °C; its value for the adopted module is calculated in PV-CR-02.
- $NMOT$: nominal module operating temperature of its datasheet, in °C.
- $T_{NMOT}$ and $G_{NMOT}$: ambient temperature (@@DB_NMOT_AMBIENT@@ °C) and irradiance (@@DB_NMOT_IRRADIANCE@@ W/m²) of the NMOT test.
- $G$: design irradiance, @@DB_IRRADIANCE@@ W/m².
- $\Delta T_{mount}$: temperature rise of the mounting, @@DB_MOUNTING_RISE@@ °C.

The basic wind speed $V$ is the design gust of the wind code adopted in PV-CR-04, at the height and with the recurrence that code defines. For the thermal model a separate wind speed at the height of the modules of @@DB_WIND_SPEED@@ m/s is used, low because the unfavourable case for the cell temperature is little wind.

@@EY_OPEN_WIND@@

# Monthly characterisation of the solar resource

@@EY_RESOURCE@@

## Calculation methodology of the solar resource

@@SR_METHOD@@

# Solar geometry and transposition to the array plane

@@SR_DEVELOPMENT@@

## Monthly results of the solar resource

@@SR_RESULTS@@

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

The standard uncertainty of the solar resource, $\sigma_{irr}$, is a declared project datum: **@@EY_SIG_IRRADIANCE@@ %**. This report does not split it into that of the data source and the year-to-year variability; in PV-CR-03 it is combined in quadrature with the uncertainties of the model, the losses and the year-to-year variability of production.

The reference yield of the array plane, according to IEC 61724-1, is the quotient of the irradiation on the plane and the reference irradiance:

$$ Y_r = \frac{H_{POA}}{G_{STC}} $$

Where:

- $Y_r$: reference yield, in kWh/kWp·year, equal to **@@EY_MEMO_YR@@ kWh/kWp·year**.
- $H_{POA}$: annual irradiation on the array plane, in kWh/m²·year.
- $G_{STC}$: reference irradiance of the standard test conditions, 1 kW/m².

# Table of closed outputs to PV-CR-02, PV-CR-03 and PV-CR-04

| **Closed output** | **Adopted value** | **Destination document** |
|---|---|---|
| Design ambient temperatures ($T_{amb,min}$ / $T_{amb,max}$) | @@DB_AMBIENT_MIN@@ °C / @@DB_AMBIENT_MAX@@ °C | PV-CR-02 |
| Annual irradiation on the array plane ($H_{POA}$) | @@SR_POA_ANNUAL@@ kWh/m²·year | PV-CR-03 |
| Incidence angle loss | @@EY_INC_INCIDENCE_LOSS@@ % | PV-CR-03 |
| Annual loss by shade between rows | @@EY_ROW_ANNUAL_LOSS@@ % | PV-CR-03 |
| Solar resource uncertainty ($\sigma_{irr}$) | @@EY_SIG_IRRADIANCE@@ % | PV-CR-03 |
| Mounting geometry ($\beta$ / $A$ / altitude $z$) | @@SR_TILT@@° / @@SR_AZIMUTH@@° / @@SR_ALTITUDE@@ m | PV-CR-04 |
| Basic wind speed ($V$) | @@WA_BASIC_SPEED@@@@GW_BASIC_SPEED@@ m/s | PV-CR-04 |
| Row pitch ($p$) | @@AL_ADOPTED_ROW_PITCH@@ m | PV-CR-04 |
| Projected depth of the array ($B_{proj}$) | @@AL_ADOPTED_PROJECTED_WIDTH@@ m | PV-CR-04 |
| Number of modules / peak power | @@AL_ADOPTED_COUNT@@ / @@AL_ADOPTED_KWP@@ kWp | PV-CR-02 |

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
