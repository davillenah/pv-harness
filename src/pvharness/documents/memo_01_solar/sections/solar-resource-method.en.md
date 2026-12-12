The energy finally usable by a photovoltaic system is not obtained directly from the available climate data.

First the apparent motion of the Sun relative to the Earth must be characterized. Then the energy available outside the atmosphere is determined, the energy that actually crosses the atmosphere is assessed and finally the results are corrected according to the actual orientation and tilt of the photovoltaic modules.

## General sequence

The calculation sequence adopted is the following:

![](./assets/solar_sequence.png)

::: {custom-style="Anexo"}
Figure @@FIG_SEQUENCE@@. Sequence diagram for determining the irradiation on the collector plane.
:::

The sequence shows the dependence between the variables used in the study.

Each parameter is obtained from the previously calculated results until the total irradiation available on the photovoltaic collector plane is finally determined.

## Variables used

The calculations of the following sections use several astronomical, atmospheric and geometric variables.

To ease the reading of the document and the interpretation of the equations, the symbols used, their physical meaning and their units are summarized below.

| **Symbol** | **Description** | **Unit** |
|----------|----------|----------|
| $\phi$ | Geographic latitude | ° |
| $\beta$ | Module tilt | ° |
| $A$ | Plane azimuth (from North towards East) | ° |
| $\gamma$ | Azimuth in the Duffie–Beckman convention $(\gamma = A - 180^\circ$, zero towards the south, east negative and west positive$)$ | ° |
| $\gamma_s$ | Solar azimuth, in the same convention as $\gamma$ | ° |
| $n$ | Monthly mean day | - |
| $\delta$ | Solar declination | ° |
| $\omega_{s}$ | Sunset hour angle | ° |
| $N$ | Theoretical day length | h |
| $\bar{H}_{o}$ | Extraterrestrial irradiation | kWh/m²·day |
| $\bar{H}$ | Global horizontal irradiation | kWh/m²·day |
| $\bar{K}_{T}$ | Atmospheric clearness index | - |
| $\bar{K}_{d}$ | Diffuse fraction | - |
| $\bar{H}_{d}$ | Diffuse irradiation | kWh/m²·day |
| $\bar{H}_{b}$ | Beam irradiation | kWh/m²·day |
| $\bar{R}_{b}$ | Geometric factor | - |
| $\omega$ | Solar hour angle | ° |
| $\theta$ | Solar angle of incidence on the plane | ° |
| $\theta_z$ | Solar zenith angle | ° |
| $r_t$ | Hourly distribution factor of global irradiation | 1/h |
| $r_d$ | Hourly distribution factor of diffuse irradiation | 1/h |
| $I_b$ | Hourly horizontal beam irradiance | kWh/m²·h |
| $n_N$, $n_E$ | Horizontal (North and East) components of the solar vector | - |
| $G_{sc}$ | Solar constant | kW/m² |
| $\bar R$ | Global transposition factor | - |
| $\bar{H}_{T}$ | Irradiation on the tilted plane | kWh/m²·day |
| $\bar{H}_{bn}$ | Direct normal irradiation | kWh/m²·day |
| $\rho$ | Ground albedo | - |
| $d_m$ | Days of the month | d |
| $\alpha_s$ | Solar altitude | ° |
| $a$, $b$ | Coefficients of the Collares-Pereira and Rabl correlation | - |
| $P$ | Relative use of the theoretical optimum | % |
| $\bar{H}_{T,opt}$ | Irradiation on the plane of the theoretical optimum | kWh/m²·day |
| $b_0$ | Coefficient of the ASHRAE incidence angle model | - |
| $L_{loc}$, $L_{ref}$ | Longitude of the site and of the standard meridian | ° |
| $E_t$ | Equation of time | min |

## Mathematical models adopted

The calculation procedure of this report combines astronomical, meteorological and geometric models widely accepted in the specialized literature.

Each formulation is used for a specific stage of the calculation, as summarized below.

| **Model** | **Application in this report** |
|-----------|-----------|
| **Klein (1977)** | Determination of the representative mean days of each month. |
| **Cooper (1969)** | Calculation of the solar declination. |
| **@@CLAUSE_MODEL_SOURCE_LABEL@@** | Monthly mean global horizontal irradiation. |
| **Collares-Pereira and Rabl (1979)** | Diffuse fraction and hourly distribution of global irradiation. |
| **Liu and Jordan (1963)** | Diffuse decomposition and isotropic model of transposition to the tilted plane. |
| **Own hourly integration** | Geometric transposition factor for any azimuth. |

Each of these models has been widely validated in the specialized literature and is part of the methodologies traditionally used in photovoltaic engineering.
