# Introduction

The purpose of this study is to determine the amount of solar energy available on the surface intended for the photovoltaic modules of the project.

Although solar energy is usually associated directly with the presence of the Sun, the available energy resource depends simultaneously on many variables. They include the geographic location of the site, the time of the year, the length of the days, the atmospheric conditions and the orientation and tilt of the photovoltaic modules.

For this reason the energy usable for photovoltaic generation cannot be defined by a single parameter or an isolated measurement. An ordered sequence of calculations is needed to turn the available climate information into a reliable estimate of the irradiation incident on the collector plane.

The final result of this study is the total irradiation available on the photovoltaic collector plane, expressed in kilowatt-hours per square metre per day. This parameter is then the basis for the energy sizing of the system and for the estimate of the expected electricity production.

# Design data

The geographic location of the project is the starting point of the whole analysis.

The position of the site on the Earth determines the apparent path of the Sun along the year and, consequently, the amount of energy available to a photovoltaic installation.

The orientation and tilt of the modules also directly influence the amount of radiation that can finally be captured and converted into electricity.

The design and location parameters given below are adopted for this calculation report.

## Site

The installation under analysis corresponds to:

* **Client:** @@CLIENT@@
* **Site / Plant:** @@SITE@@
* **Locality:** @@LOCALITY@@
* **Province / State:** @@PROVINCE@@
* **Country:** @@COUNTRY@@

The site is located in a region with climate conditions suitable for photovoltaic distributed generation.

![](./assets/google-earth.png){ width=50% }

::: {custom-style="Anexo"}
Figure 1. Project site.
:::

## Geographic location

The geographic location is the set of reference coordinates used for all the astronomical and energy calculations of this report. The site parameters are detailed below:

* **Latitude $(\phi)$:** $@@LATITUDE@@^\circ (\text{@@LATITUDE_DMS@@})$
* **Longitude $(L_{loc})$:** $@@LONGITUDE@@^\circ \text{ } (\text{@@LONGITUDE_DMS@@})$
* **Standard meridian $(L_{ref})$:** $@@STANDARD_MERIDIAN@@^\circ \text{ } (\text{@@TIME_ZONE@@})$
* **Altitude above sea level:** $\approx @@ALTITUDE@@\;m$

## Photovoltaic array configuration

The geometric parameters and surrounding conditions detailed below are adopted to calculate the irradiation on the tilted plane.

These values define the orientation and physical configuration considered in all the calculations of this report.

- **Plane tilt $(\beta)$:** $@@TILT@@^\circ \text{ } (\text{adopted by structural / wind criterion})$
- **Plane azimuth $(A)$:** $@@AZIMUTH@@^\circ @@AZIMUTH_CARDINAL@@ (\gamma \text{=} @@AZIMUTH_DUFFIE@@^\circ \text{in the Duffie–Beckman convention})$
- **Ground albedo $(\rho)$:** $@@ALBEDO@@ \text{ } (\text{standard surface of natural ground / pavement})$
- **Mounting height:** $\approx @@MOUNT_HEIGHT@@\text{ m on an existing steel structure}$

The plan layout of the photovoltaic array and its orientation relative to geographic North are shown in the following figure.

![](./assets/azimut.png){ width=65% }

::: {custom-style="Anexo"}
Figure 2. Azimuth of the collector plane relative to geographic North $(A = @@AZIMUTH@@^\circ)$.
:::

According to the survey on satellite imagery, the longitudinal axis of the existing structure has a bearing of $@@STRUCTURE_BEARING@@^\circ$, so its normal towards the northern quadrant points to $@@STRUCTURE_NORMAL@@^\circ$. The adopted azimuth $(@@AZIMUTH@@^\circ)$ follows the line of the existing structure, deviating only $@@AZIMUTH_DEVIATION@@^\circ$ from its geometric normal and remaining within the zone of maximum energy capture (Figure 4).

**Scope:** The mechanical verification of the existing structure and its mounting height $(@@MOUNT_HEIGHT@@\text{ m})$ are outside the scope of this document. For the purposes of this energy analysis only the angles $\beta$ and $A$ intervene; the impact of nearby obstructions and mutual shading is assessed separately in report **FV-MC-05**.

## Physical parameters

The solar constant represents the mean energy flux from the Sun measured outside the atmosphere and is one of the fundamental parameters of the calculation models adopted.

- **Solar constant $(G_{sc})$:** $@@SOLAR_CONSTANT_W@@\;W/m^2$ $(@@SOLAR_CONSTANT_KW@@\;kW/m^2)$

The value of $@@SOLAR_CONSTANT_W@@\;W/m^2$ (Duffie and Beckman, 2013) is adopted, consistent with the one used in the formulation of the Collares-Pereira and Rabl and Liu and Jordan correlations used in this report. In the extraterrestrial irradiation equation it is used as $G_{sc} = @@SOLAR_CONSTANT_KW@@\;kW/m^2$, so the result is obtained directly in $kWh/m^2\cdot\text{day}$.

## Source of meteorological information

The monthly mean values of global horizontal irradiation ($\bar{H}$) and ambient temperature ($T_{amb}$) are obtained from the **@@DATA_SOURCE@@** satellite database of the _Joint Research Centre_ of the European Commission (@@DATA_TOOL@@, *Monthly radiation* tool / MRcalc), corresponding to the average of the period **@@DATA_PERIOD@@** for the exact site coordinates.

The tool delivers the accumulated monthly irradiation in $\text{kWh/m}^2\cdot\text{month}$; the mean daily value of each month is obtained by dividing that total by the corresponding number of calendar days (taking @@FEBRUARY_DAYS@@ days for February).

**@@DATA_SOURCE@@** is adopted as the design database because it is a continuous satellite series of @@DATA_YEARS@@ years, with a native spatial resolution of about $@@DATA_RESOLUTION_KM@@\text{ km}$ ($\sim @@DATA_RESOLUTION_DEG@@^\circ$) and validated for the region. As a complementary reference and local comparison, *Annex I of the Solar Resource Guide* of the Under-secretariat of Renewable Energy and Energy Efficiency (SSERyEE, based on the *Solar Energy Atlas of the Argentine Republic* by Grossi Gallegos and Righini) and the **NASA POWER** climatology series were also considered.

Processing the @@DATA_SOURCE@@ database for the site coordinates gives the mean daily global horizontal irradiation representative of each month of the year.

These values are the starting meteorological information used in the later calculations of atmospheric characterization and transposition to the tilted plane.

The monthly distribution adopted for this report is presented below.

| **Month** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** | **Annual avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}$ [$\text{kWh/m}^2\cdot\text{day}$]** | @@ROW_GHI_SOURCE@@ |

*Note: The annual average ($@@GHI_DAILY@@\text{ kWh/m}^2\cdot\text{day}$) is the mean weighted by the number of days of each month ($@@GHI_ANNUAL_PRECISE@@\text{ kWh/m}^2\cdot\text{year}$).*

<!--
The horizontal irradiation of @@DATA_SOURCE@@ exceeds that of Annex I by @@GHI_DIFF_ANNEX_PCT@@ % (@@GHI_DAILY@@ against @@GHI_ANNEX@@ kWh/m²·day) and is @@GHI_DIFF_NASA_PCT@@ % lower than that of NASA POWER (@@GHI_NASA@@ kWh/m²·day). The implications for the uncertainty of the resource are analysed in the section «Verification of results».
-->

# General calculation methodology

The energy finally usable by a photovoltaic system is not obtained directly from the available climate data.

First the apparent motion of the Sun relative to the Earth must be characterized. Then the energy available outside the atmosphere is determined, the energy that actually crosses the atmosphere is assessed and finally the results are corrected according to the actual orientation and tilt of the photovoltaic modules.

## General sequence

The calculation sequence adopted is the following:

![](./assets/diagrama-de-secuencia.jpg)

::: {custom-style="Anexo"}
Figure 3. Sequence diagram for determining the irradiation on the collector plane.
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
| $\gamma$ | Azimuth in the Duffie–Beckman convention $(\gamma = -A)$ | ° |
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

## Mathematical models adopted

The calculation procedure of this report combines astronomical, meteorological and geometric models widely accepted in the specialized literature.

Each formulation is used for a specific stage of the calculation, as summarized below.

| **Model** | **Application in this report** |
|-----------|-----------|
| **Klein (1977)** | Determination of the representative mean days of each month. |
| **Cooper (1969)** | Calculation of the solar declination. |
| **@@DATA_SOURCE@@ (JRC)** | Monthly mean global horizontal irradiation. |
| **Collares-Pereira and Rabl (1979)** | Diffuse fraction and hourly distribution of global irradiation. |
| **Liu and Jordan (1963)** | Diffuse decomposition and isotropic model of transposition to the tilted plane. |
| **Own hourly integration** | Geometric transposition factor for non-zero azimuths. |

Each of these models has been widely validated in the specialized literature and is part of the methodologies traditionally used in photovoltaic engineering.

# Calculation

## Solar geometry and apparent motion of the Sun

Solar geometry is the physical basis of the whole energy analysis of the solar resource.

The Earth does not keep a constant position relative to the Sun during the year. Because of its orbital motion and the tilt of its rotation axis, the apparent position of the Sun varies continuously, changing day length, solar altitude and the energy available on the surface.

This phenomenon causes the seasons and explains the seasonal variations observed in the availability of the solar resource.

The correct characterization of these phenomena allows the energy available for photovoltaic applications to be estimated accurately.

### Representative mean days

The monthly assessment of the solar resource does not require the individual analysis of every day of the year.

To represent the mean behaviour of each month, the representative mean days proposed by Klein (1977) are used, which reproduce the average conditions of each month with sufficient accuracy.

Applying this criterion leads to one representative day for each calendar month, expressed both as a conventional date and as its Julian day number.

The values adopted for this study are presented below.

| **Item** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Mean day** | @@ROW_MEAN_DAY@@ |
| **$n$** | @@ROW_DAY_NUMBER@@ |

These values are the equivalent Julian days used for all later astronomical calculations.

### Solar declination

The solar declination is the apparent angular displacement of the Sun relative to the equatorial plane of the Earth.

This parameter describes the relative position of the Earth with respect to the Sun during the year and is one of the fundamental variables of solar geometry.

It is calculated with the expression proposed by Cooper (1969):

$$ \delta = 23.45 \cdot \sin \left(360 \cdot \frac{284+n}{365}\right) \quad [^\circ] $$

Where:

- **$\delta$:** solar declination.
- **$n$:** Julian day of the mean day of the month.

### Sunset hour angle

The sunset hour angle is the angular displacement between solar noon and sunset.

From this parameter the effective day length and the available extraterrestrial energy can be determined.

$$ \omega_{s} = \arccos ( -\tan\phi \cdot \tan\delta ) \quad [^\circ] $$

Where:

- **$\omega_{s}$:** sunset hour angle.
- **$\phi$:** geographic latitude.
- **$\delta$:** solar declination.

### Theoretical day length

Once the sunset hour angle is known, the theoretical maximum length of each day can be obtained.

$$ N = \frac{2}{15} \omega_{s} \quad [\text{hours}] $$

Where:

- **$N$:** theoretical maximum day length.
- **$\omega_{s}$:** sunset hour angle.
- **15:** apparent angular velocity of the Earth rotation in degrees per hour.

The theoretical day length is a fundamental parameter for estimating the solar energy available along the year.

## Extraterrestrial irradiation

The energy emitted by the Sun undergoes several losses before reaching the surface of the Earth.

To understand their magnitude, the energy available outside the atmosphere must first be estimated.

This energy is called extraterrestrial irradiation and is the maximum theoretically available energy resource.

The mean daily extraterrestrial irradiation is obtained with:

$$ \bar{H}_{o} = \frac{24 \cdot G_{sc}}{\pi} \left( 1 + 0.033\cos \frac{360n}{365} \right) \cdot \left( \cos \delta \cos \phi \sin \omega_{s} + \frac{\pi \omega_{s}}{180} \sin \delta \sin \phi \right) \quad \left[ \frac{kWh}{m^{2}\cdot \text{day}} \right]
$$

Where:

- **$\bar{H}_{o}$:** mean daily extraterrestrial irradiation.
- **$G_{sc}$:** solar constant.
- **$n$:** Julian day.
- **$\delta$:** solar declination.
- **$\phi$:** geographic latitude.
- **$\omega_s$:** sunset hour angle.

This parameter is the theoretical upper limit of the energy resource available in each period analysed.

## Atmospheric characterization

The atmosphere significantly modifies the radiation coming from the Sun.

On its way to the surface, solar radiation undergoes absorption, reflection, scattering and diffusion.

As a consequence, the energy available on the ground is always lower than the energy available outside the atmosphere.

These losses are characterized by the atmospheric clearness index.

### Atmospheric clearness index

The clearness index relates the energy measured on the surface to the energy available outside the atmosphere.

$$ \bar{K}_{T} = \frac{\bar{H}}{\bar{H}_{o}} $$

Where:

- **$\bar{K}_{T}$:** atmospheric clearness index.
- **$\bar{H}$:** global horizontal irradiation.
- **$\bar{H}_{o}$:** extraterrestrial irradiation.

This indicator quantifies indirectly the mean transparency of the atmosphere in each month.

High values of $\bar{K}_{T}$ indicate relatively transparent atmospheres, while low values reflect greater atmospheric losses.

## Decomposition of solar radiation

The global solar radiation reaching the horizontal surface $(\bar{H})$ consists of two distinct physical fractions: **beam radiation** $(\bar{H}_b)$, which arrives in a straight line from the solar disc without deviation, and **diffuse radiation** $(\bar{H}_d)$, the energy scattered by atmospheric molecules, aerosols and clouds before reaching the ground.

This separation is indispensable for the later transposition to the tilted plane, since each component follows a different geometric law with respect to the tilt $(\beta)$ and azimuth $(A)$ of the array.

### Diffuse fraction

The monthly proportion of diffuse radiation to global horizontal radiation $(\bar{K}_d = \bar{H}_d / \bar{H})$ is estimated with the correlation of Collares-Pereira and Rabl $(1979)$:

$$ \bar{K}_{d} = 0.775 + 0.00606(\omega_{s}-90) - [0.505 + 0.00455(\omega_{s}-90)] \cos(115\bar{K}_{T}-103) $$

Where:

* **$\bar{K}_{d}$:** monthly mean diffuse fraction (dimensionless).
* **$\omega_{s}$:** sunset hour angle for the mean day of the month, in degrees $(^\circ)$. The argument of the cosine must also be evaluated in degrees.
* **$\bar{K}_{T}$:** monthly mean clearness index $(\bar{H} / \bar{H}_0$, dimensionless).

### Diffuse and beam horizontal components

Once the diffuse fraction is determined, the mean daily diffuse horizontal irradiation $(\bar{H}_d)$ and the horizontal beam component $(\bar{H}_b)$ are obtained respectively with:

$$ \bar{H}_{d} = \bar{K}_{d} \cdot \bar{H} $$

Where:

* **$\bar{H}$:** monthly mean daily global horizontal irradiation, in $\text{kWh/m}^2\cdot\text{day}$.
* **$\bar{H}_{d}$:** monthly mean daily diffuse horizontal irradiation, in $\text{kWh/m}^2\cdot\text{day}$.
* **$\bar{H}_{b}$:** monthly mean daily beam horizontal irradiation, in $\text{kWh/m}^2\cdot\text{day}$.


## Transposition to the collector plane

The climate data available in solar atlases and meteorological databases are usually given for horizontal surfaces.

The horizontal radiation components must therefore be transformed to the actual tilted collector plane.

### Geometric factor of beam radiation

The beam component is corrected with the geometric transposition factor:

$$ \bar{R}_{b} = \frac{ \cos(\phi + \beta)\cos\delta\sin\omega'_{s} + \left(\frac{\pi}{180}\right)\omega'_{s}\sin(\phi+\beta)\sin\delta }{
\cos\phi\cos\delta\sin\omega_{s} + \left(\frac{\pi}{180}\right)\omega_{s}\sin\phi\sin\delta } $$

With:

$$ \omega'_{s} = \min \left[ \arccos(-\tan\phi\tan\delta); \arccos(-\tan(\phi+\beta)\tan\delta) \right] $$

Where:

- **$\bar{R}_{b}$:** monthly mean geometric factor.
- **$\phi$:** geographic latitude.
- **$\beta$:** module tilt.
- **$\delta$:** solar declination.
- **$\omega_s$:** horizontal hour angle.
- **$\omega'_s$:** hour angle of the tilted plane.

This factor corrects the beam component according to the actual geometry of the photovoltaic array.

#### Plane with non-zero azimuth

The closed expression above is valid only for planes facing the equator (in the southern hemisphere, North; $A = 0^\circ)$. Since the project plane has an azimuth of $@@AZIMUTH@@^\circ$, applying it directly would overestimate the captured beam component.

For the adopted configuration the factor $\bar{R}_b$ is therefore determined by hourly integration over the mean day of each month:

$$
\bar{R}_{b} =
\frac{\int_{-\omega_s}^{\omega_s} I_{b}\,\dfrac{\max(0,\cos\theta)}{\cos\theta_{z}}\,dt}
{\int_{-\omega_s}^{\omega_s} I_{b}\,dt}
$$

With:

$$
\cos\theta =
\sin\beta\,(\cos A\,n_{N} + \sin A\,n_{E})
+
\cos\beta\,\cos\theta_{z}
$$

Where:

- **$\bar{R}_{b}$:** monthly mean geometric factor.
- **$I_b$:** hourly horizontal beam irradiance.
- **$\omega$:** solar hour angle.
- **$n_N$:** northward horizontal component of the solar vector, $n_{N} = \sin\delta\cos\phi - \cos\delta\sin\phi\cos\omega$.
- **$n_E$:** eastward horizontal component of the solar vector, $n_{E} = -\cos\delta\sin\omega$.
- **$\cos\theta_z$:** cosine of the solar zenith angle, $\sin\phi\sin\delta + \cos\phi\cos\delta\cos\omega$.
- **$\theta_z$:** solar zenith angle.
- **$\theta$:** solar angle of incidence on the collector plane.

The hourly horizontal beam irradiance is obtained from the hourly distribution of the daily global and diffuse irradiations:

$$ I_{b}(\omega) = \bar{H}\,r_{t}(\omega) - \bar{H}_{d}\,r_{d}(\omega) \quad [kWh/m^2\cdot h] $$
 
$$ r_{d} = \frac{\pi}{24}\,\frac{\cos\omega - \cos\omega_s}{\sin\omega_s - \dfrac{\pi\,\omega_s}{180}\cos\omega_s}, \qquad r_{t} = r_{d}\,(a + b\cos\omega) $$
 
$$ a = 0.409 + 0.5016\sin(\omega_s - 60^\circ), \qquad b = 0.6609 - 0.4767\sin(\omega_s - 60^\circ) $$

Where:

- **$r_d$:** hourly distribution factor of diffuse irradiation (Liu and Jordan, 1963).
- **$r_t$:** hourly distribution factor of global irradiation (Collares-Pereira and Rabl, 1979).
- **$a$, $b$:** coefficients of the Collares-Pereira and Rabl correlation.
- **$\bar{H}_d$:** mean daily diffuse horizontal irradiation.
- **$\bar{H}$:** mean daily global horizontal irradiation.

The factor $\bar{R}_b$ is integrated between sunrise and sunset $(-\omega_s \le \omega \le \omega_s)$ with a discrete sum of @@INTEGRATION_POINTS@@ equally spaced points, using a time step:

$$ dt = \frac{d\omega}{15} \quad [\text{h}] $$

where $\omega$ is the hour angle expressed in solar time.

The beam component is counted only when the Sun is above the horizon $(\cos\theta_z > @@MIN_COS_ZENITH@@)$ and the plane receives irradiation on its front face $(\cos\theta > 0)$. Outside these conditions the contribution is taken as zero.

This procedure avoids numerical singularities near the horizon and guarantees that only radiation actually incident on the collector surface is counted.

<!-- The closed expression is kept as a reference for the condition $A = 0^\circ$ and as an internal check of the hourly procedure (section «Verification of results»). -->

### Total irradiation on the tilted plane

The irradiation available on the photovoltaic collector plane is the sum of three independent energy contributions:

- beam component transposed to the tilted plane;
- diffuse component from the sky hemisphere;
- component reflected by the surrounding ground.

The total irradiation on the tilted plane is calculated with the isotropic model of Liu and Jordan (1963):

$$ \bar{H}_{T} = \bar{H}_{b}\bar{R}_{b} + \bar{H}_{d} \left( \frac{1+\cos\beta}{2} \right) + \bar{H} \rho \left( \frac{1-\cos\beta}{2}
\right) \left[ \frac{kWh}{m^2\cdot \text{day}} \right]$$

Where:

- **$\bar{H}_{T}$:** total irradiation on the tilted plane.
- **$\bar{H}_{b}$:** mean daily beam horizontal irradiation.
- **$\bar{R}_{b}$:** geometric transposition factor.
- **$\bar{H}_{d}$:** mean daily diffuse horizontal irradiation.
- **$\beta$:** tilt of the photovoltaic module.
- **$\bar{H}$:** mean daily global horizontal irradiation.
- **$\rho$:** ground albedo.

This equation brings together the effects of orientation, tilt and ground reflection on the irradiation incident on the collector plane.

The isotropic model assumes that diffuse irradiation is uniformly distributed over the sky hemisphere, so it does not explicitly represent circumsolar or horizon brightening.

### Global transposition factor

The global transposition factor quantifies the energy gain or loss of installing the photovoltaic modules at a given tilt with respect to a horizontal surface.

This coefficient directly compares the energy available on the collector plane with that available on a horizontal surface at the same site.

$$ \bar{R} = \frac{\bar{H}_{T}}{\bar{H}} $$

Where:

- **$\bar{R}$:** monthly mean global transposition factor.
- **$\bar{H}_{T}$:** total irradiation incident on the tilted plane.
- **$\bar{H}$:** mean daily global horizontal irradiation.

Values above one indicate an energy gain over the horizontal surface, and values below one a reduction of the captured energy.

## Orientation and tilt analysis

To verify the geometric performance of the projected placement $(\beta = @@TILT@@^\circ;\ A = @@AZIMUTH@@^\circ)$, the mean annual irradiation on the adopted plane is compared with the theoretical maximum at the site. The relative utilization $(P)$ is defined as:

$$ P = \frac{ \bar{H}_{T} }{ \bar{H}_{T,\text{opt}} } \cdot 100 \quad [\%] $$

Where:

* **$P$:** relative utilization of the adopted configuration, in percent $[\%]$.
* **$\bar{H}_{T}$:** mean annual global irradiation on the adopted tilted plane, in $\text{kWh/m}^2\cdot\text{day}$.
* **$\bar{H}_{T,\text{opt}}$:** theoretical maximum mean annual global irradiation for the location, in $\text{kWh/m}^2\cdot\text{day}$.

To identify the optimum and show the sensitivity of the resource to orientation and tilt, a full parametric sweep was made $(@@SWEEP_TILT_MIN@@^\circ \le \beta \le @@SWEEP_TILT_MAX@@^\circ;\ @@SWEEP_AZ_MIN@@^\circ \le A < @@SWEEP_AZ_MAX@@^\circ)$ with the same transposition model. The results are shown in the irradiation disc of Figure 4.

![](./assets/disco_irradiacion_calculado.png){ width=65% }

::: {custom-style="Anexo"}
Figure 4. Irradiation disc calculated with the data of this report. The star marks the adopted configuration.
:::

The sweep gives an annual optimum of $\bar{H}_{T,\text{opt}} = @@POA_OPTIMUM@@\text{ kWh/m}^2\cdot\text{day}$ for $\beta \approx @@TILT_OPTIMUM@@^\circ$ and $A = @@AZIMUTH_OPTIMUM@@^\circ$ (due North). The adopted configuration reaches $\bar{H}_T = @@POA_DAILY@@\text{ kWh/m}^2\cdot\text{day}$, a relative utilization of:

$$ P = \frac{@@POA_DAILY@@}{@@POA_OPTIMUM@@} \cdot 100 = @@UTILIZATION_PCT@@\;\% $$

This marginal geometric loss of $@@UTILIZATION_LOSS_PCT@@\;\%$ with respect to the theoretical optimum justifies adopting the reduced tilt of $@@TILT@@^\circ$, giving priority to lower wind loads and to fitting the existing structure without significantly compromising annual capture.

### Sensitivity to tilt and azimuth

To quantify the effect of tilt on the available resource, the annual irradiation on the collector plane was assessed for different values of $(\beta)$, keeping the azimuth adopted for the project constant.

The results show the energy sensitivity associated with the tilt of the photovoltaic array.

| **$\beta$ $[^\circ]$** | @@ROW_TILT_SENS_HEADER@@ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_TILT_SENS_POA@@ |
| **Relative to maximum $[\%]$** | @@ROW_TILT_SENS_RELATIVE@@ |

Likewise, the influence of the orientation of the collector plane on the available annual irradiation was analysed.

The adopted tilt was kept constant and the response of the model to different deviations from geographic North was assessed.

The results are summarized below.

| **$A$ $[^\circ]$** | @@ROW_AZIMUTH_SENS_HEADER@@ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_AZIMUTH_SENS_POA@@ |
| **Relative to $A = 0^\circ$ $[\%]$** | @@ROW_AZIMUTH_SENS_RELATIVE@@ |

The results show that the adopted orientation has a small influence on the available resource. In this case the project azimuth $(A = @@AZIMUTH@@^\circ)$ produces a decrease of only $@@AZIMUTH_LOSS_PCT@@\;\%$ with respect to due North $(A = 0^\circ)$.

Regarding tilt, annual irradiation shows a wide plateau between $@@PLATEAU_TILT_MIN@@^\circ$ and $@@PLATEAU_TILT_MAX@@^\circ$, within which the variations of capture are below $@@PLATEAU_TOLERANCE_PCT@@\;\%$. The energy yield is therefore not very sensitive to moderate changes of the tilt angle.

Considering that the array is installed on an existing structure about $@@MOUNT_HEIGHT@@\text{ m}$ high and that wind loads increase with tilt, an angle of $\beta = @@TILT@@^\circ$ is adopted. This configuration reduces annual capture by only $@@TILT_LOSS_PCT@@\;\%$ with respect to the maximum for the same azimuth.

Finally, the sensitivity analysis shows that a variation of albedo between $\rho = @@ALBEDO_SENS_MIN@@$ and $\rho = @@ALBEDO_SENS_MAX@@$ changes the annual irradiation on the collector plane by about $@@ALBEDO_EFFECT_PCT@@\;\%$, so the influence of this parameter is negligible for this study.

<!--
### Verification and comparison of results

To validate both the calculation algorithm and the representativeness of the adopted meteorological database, three independent verifications were made:

#### 1. Internal consistency of the transposition algorithm
For the particular case of due North orientation $(A = 0^\circ)$, the hourly integration used for planes with non-zero azimuth reproduces the closed analytical formulation of Liu and Jordan with a mean annual deviation of only $@@CLOSED_FORM_DEVIATION_PCT@@\;\%$ in $\bar{H}_T$, confirming the mathematical consistency of the numerical procedure.

#### 2. Comparison of the transposition factor $(\bar{R})$ with Annex II of SSERyEE
The monthly transposition factors $(\bar{R} = \bar{H}_T / \bar{H})$ of this report were compared with the reference tables of *Annex II of the Solar Resource Guide* (SSERyEE, station @@REF_STATION@@, latitude $@@REF_STATION_LATITUDE@@$) for a surface with $\beta = @@REF_TILT@@^\circ$ and $A = @@REF_AZIMUTH@@^\circ$:

| **Source of factor $\bar{R}$ $(\beta = @@REF_TILT@@^\circ,\ A = @@REF_AZIMUTH@@^\circ)$** | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **Avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Annex II SSERyEE** | @@ROW_REF_R_ANNEX@@ |
| **This report** | @@ROW_REF_R_MODEL@@ |

The monthly values agree closely, with a maximum single difference of $@@REF_R_MAX_DIFF@@$ and exact coincidence of the annual arithmetic mean $(@@REF_R_MODEL_MEAN@@)$.

#### 3. Sensitivity to alternative meteorological sources
Finally, the annual irradiation on the design plane $(\beta = @@TILT@@^\circ,\ A = @@AZIMUTH@@^\circ)$ was assessed with different climate databases available for the site and compared with the internal transposition algorithm of PVGIS:

| **Meteorological database and transposition method** | $\bar{H}$ $[\text{kWh/m}^2\cdot\text{day}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{day}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{year}]$ | **Difference vs. adopted $[\%]$** |
| :--- | :---: | :---: | :---: | :---: |
| **@@DATA_SOURCE@@ (own model, adopted)** | @@ROW_COMPARE_ADOPTED@@ |
| @@DATA_SOURCE@@ (PVGIS hourly transposition) | @@ROW_COMPARE_PVGIS@@ |
| NASA POWER (own model) | @@ROW_COMPARE_NASA@@ |
| Annex I SSERyEE (own model) | @@ROW_COMPARE_ANNEX@@ |

The model developed gives a value of $\bar{H}_T$ $@@POA_DIFF_PVGIS_PCT@@\;\%$ lower than the native hourly calculation of PVGIS $(@@POA_DAILY@@\text{ against }@@POA_PVGIS@@\text{ kWh/m}^2\cdot\text{day})$, which places the adopted estimate slightly on the conservative side. As for the comparison between databases, the historical ground series of Annex I of SSERyEE (surveys of the @@ANNEX_SURVEY_DECADE@@s) underestimates the resource by $@@POA_DIFF_ANNEX_PCT@@\;\%$ against modern satellite series (@@DATA_SOURCE@@ and NASA POWER), which are closely consistent with each other. This dispersion band between sources $(@@SOURCE_SPREAD_MIN_PCT@@\;\%\text{ to }@@SOURCE_SPREAD_MAX_PCT@@\;\%$, understood as the spread between models and not as a statistical confidence interval) must be considered in the energy sensitivity analysis of report **FV-MC-09**.
-->

# Results

Once all the stages of the procedure are completed, the astronomical, meteorological and energy parameters obtained for each month can be brought together in a single presentation.

The following table summarizes the main variables involved and the final results used to determine the irradiation available on the adopted collector plane.

| **Parameter** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** | **Annual avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$n$** | @@ROW_DAY_NUMBER_SUMMARY@@ |
| **$\delta$ $[^\circ]$** | @@ROW_DECLINATION@@ |
| **$\omega_{s}$ $[^\circ]$** | @@ROW_SUNSET_ANGLE@@ |
| **$N$ $[\text{h}]$** | @@ROW_DAY_LENGTH@@ |
| **$\bar{H}_{0}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_EXTRATERRESTRIAL@@ |
| **$\bar{H}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_GHI@@ |
| **$\bar{K}_{T}$** | @@ROW_CLEARNESS_INDEX@@ |
| **$\bar{H}_{d}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_DIFFUSE_HORIZONTAL@@ |
| **$\bar{H}_{b}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_BEAM_HORIZONTAL@@ |
| **$\bar{R}$** | @@ROW_TRANSPOSITION_FACTOR@@ |
| **$\bar{R}_{b}$** | @@ROW_BEAM_FACTOR@@ |
| **$\bar{H}_{T}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA@@ |

The results show the characteristic seasonal behaviour of the solar resource at this latitude, with maxima in summer and minima in the winter months.

The adopted tilt also keeps an annual transposition factor above one, increasing the energy captured with respect to a horizontal surface.

Annual averages of daily quantities are weighted by the number of calendar days of each month $(d_m)$. The geometric factor $\bar{R}_b$ is the effective value obtained by hourly integration (section *Plane with non-zero azimuth*), whose annual average is weighted by the monthly horizontal beam irradiation:

$$ \bar{R}_{b,\text{annual}} = \frac{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}\,\bar{R}_{b,m}}{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}} $$

The seasonal evolution of global horizontal irradiation $(\bar{H})$ against the effective irradiation on the tilted plane $(\bar{H}_T)$ is shown in Figure 5.

![](./assets/irradiacion_mensual.png){ width=80% }

::: {custom-style="Anexo"}
Figure 5. Monthly horizontal and collector plane irradiation.
:::

The total irradiation on the collector plane does not come from a single physical mechanism but from the simultaneous contribution of the beam, diffuse and reflected components.

Analysing each contribution identifies the predominant energy origin of the available resource and shows the effect of the adopted geometry on the final result.

The breakdown of these components for each month is presented below.

| **Component on the tilted plane** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** | **Annual avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Beam $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA_BEAM@@ |
| **Diffuse $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA_DIFFUSE@@ |
| **Reflected $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA_REFLECTED@@ |
| **Total $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA@@ |

The beam component is the main contribution to the available resource during most of the year, about @@BEAM_SHARE_PCT@@ % of the total annual irradiation on the collector plane.

The diffuse component provides close to @@DIFFUSE_SHARE_PCT@@ %, while the ground-reflected contribution is practically negligible for the albedo values adopted.

## Main indicators of the solar resource

Although the tables above contain the full detail of the calculation, for engineering purposes it is convenient to condense the most relevant information into a small set of representative indicators.

The parameters below summarize the main characteristics of the solar resource available at the site and are the reference values for the later reports of the project.

| **Indicator** | **Value** |
|-----------|-----------|
| **Annual horizontal irradiation** | @@GHI_ANNUAL@@ kWh/m²·year (@@GHI_DAILY@@ kWh/m²·day) |
| **Irradiation on the tilted plane** | @@POA_ANNUAL@@ kWh/m²·year (@@POA_DAILY@@ kWh/m²·day) |
| **Gain from tilt** | +@@TILT_GAIN_PCT@@ % over the horizontal plane (mean annual transposition factor $\bar{R}=@@TRANSPOSITION_FACTOR_ANNUAL@@)$ |
| **Mean peak sun hours** | @@POA_DAILY@@ h/day (1 PSH = 1 kWh/m²) |
| **Critical month** | @@CRITICAL_MONTH_CAP@@ |
| **Resource in the critical month** | @@CRITICAL_POA_DAILY@@ kWh/m²·day (@@CRITICAL_POA_MONTH@@ kWh/m²·month) |
| **Month of maximum resource** | @@PEAK_MONTH_CAP@@ |
| **Maximum resource** | @@PEAK_POA_DAILY@@ kWh/m²·day (@@PEAK_POA_MONTH@@ kWh/m²·month) |

These indicators characterize the solar potential of the site and are fundamental parameters for the later energy studies.

# Conclusions

For the adopted configuration $(\beta = @@TILT@@^\circ$, $A = @@AZIMUTH@@^\circ)$, the site has a mean irradiation on the collector plane of **@@POA_DAILY@@ kWh/m²·day** (@@POA_ANNUAL@@ kWh/m²·year), equivalent to @@POA_DAILY@@ mean peak sun hours. The selected orientation and tilt use **@@UTILIZATION_PCT@@ %** of the resource available in the theoretical optimum configuration for the region (β = @@TILT_OPTIMUM@@°, A = @@AZIMUTH_OPTIMUM@@°), with a gain of **+@@TILT_GAIN_PCT@@ %** over a horizontal plane. Compared only with the same adopted azimuth (A = @@AZIMUTH@@°), the annual maximum is @@POA_MAX_AT_AZIMUTH@@ kWh/m²·day (β = @@TILT_MAX_AT_AZIMUTH@@°), and the tilt of @@TILT@@° uses @@UTILIZATION_AT_AZIMUTH_PCT@@ % of that maximum.

The critical month is @@CRITICAL_MONTH@@ (**@@CRITICAL_POA_DAILY@@ kWh/m²·day**) and the month of maximum resource is @@PEAK_MONTH@@ (**@@PEAK_POA_DAILY@@ kWh/m²·day**).

The values obtained are the irradiation incident on the collector plane under the adopted assumptions; they are not electricity production, which is determined in report FV-MC-09.

Design assumptions adopted: tilt $\beta = @@TILT@@^\circ$ (wind criterion); albedo $\rho = @@ALBEDO@@$; azimuth $A = @@AZIMUTH@@^\circ$ measured from North towards East; $\bar H$ values from @@DATA_SOURCE@@ (@@DATA_PERIOD@@ average).

The results confirm that the adopted geometry is technically suitable for the project and are the calculation basis of the placement and layout report FV-MC-03 and of the later engineering reports.

Consequently, the site has a solar resource suitable for photovoltaic distributed generation, with a stable energy availability throughout the year and behaviour consistent with the climate of the region.

The irradiation determined in this report is the energy boundary condition used for sizing the photovoltaic system and for the electricity production estimate developed in the later reports of the project.

# References

- Collares-Pereira, M., and Rabl, A. (1979). *The Average Distribution of Solar Radiation*.

- Cooper, P. I. (1969). *The Absorption of Radiation in Solar Stills*.

- Duffie, J. A., and Beckman, W. A. (2013). *Solar Engineering of Thermal Processes*.

- Grossi Gallegos, H., and Righini, R. (2007). *Atlas de Energía Solar de la República Argentina*.

- Klein, S. A. (1977). *Calculation of Monthly Average Insolation on Tilted Surfaces*.

- Liu, B. Y. H., and Jordan, R. C. (1963). *The Long-Term Average Performance of Flat-Plate Solar-Energy Collectors*.

- Under-secretariat of Renewable Energy and Energy Efficiency. *Solar Resource Guide* and its Annexes I to VI.

- NASA POWER Project. *Prediction Of Worldwide Energy Resources, monthly climatology*.

- Joint Research Centre (EC). *@@DATA_TOOL@@, @@DATA_SOURCE@@ database*.

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Site | @@SITE@@ |
| Latitude | @@LATITUDE@@° |
| Longitude | @@LONGITUDE@@° |
| Altitude | @@ALTITUDE@@ m |
| Plane tilt | @@TILT@@° |
| Plane azimuth | @@AZIMUTH@@° |
| Albedo | @@ALBEDO@@ |
| Data source | @@DATA_SOURCE@@ (@@DATA_PERIOD@@) |

## Annex B - Graphic evidence

### Site

![Project site](./assets/google-earth.png)

### Results

![Monthly irradiation](./assets/irradiacion_mensual.png)

![Calculated irradiation disc](./assets/disco_irradiacion_calculado.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $\bar{H}$ | Global horizontal irradiation | kWh/m²·day |
| $\bar{K}_{T}$ | Clearness index | - |
| $\bar{H}_{d}$ | Diffuse irradiation | kWh/m²·day |
| $\bar{R}$ | Global transposition factor | - |
| $\bar{H}_{T}$ | Irradiation on the tilted plane | kWh/m²·day |
