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

### Solar path on the critical dates

The sun altitude at solar noon is $\alpha_s = 90^\circ - |\phi - \delta|$, with $\phi$ the latitude and $\delta$ the declination of the day. Sunrise and sunset follow from the hour angle $\omega_s$, corrected by the difference between the site longitude and the standard meridian and by the equation of time (Spencer, 1971). The solstices and the equinoxes set the extremes of the path through the year.

@@CRITICAL_DATES_TABLE@@

### Sun path chart

The apparent path of the Sun is shown in the sun path chart of Figure @@FIG_SUN_PATH@@: for the mean day of each month, the solar altitude $\alpha_s = \arcsin(\cos\theta_z)$ against the azimuth measured from geographic North, with the lines of equal solar hour $(\omega = 15^\circ\,(h - 12))$. The dashed line marks the azimuth of the adopted plane.

![](./assets/sun_path_chart.png){ width=85% }

::: {custom-style="Anexo"}
Figure @@FIG_SUN_PATH@@. Sun path chart of the site: path of the Sun on the mean day of each month and lines of solar hour.
:::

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

$$ \bar{R}_{b} = \frac{ \cos\phi_\beta\cos\delta\sin\omega'_{s} + \left(\frac{\pi}{180}\right)\omega'_{s}\sin\phi_\beta\sin\delta }{
\cos\phi\cos\delta\sin\omega_{s} + \left(\frac{\pi}{180}\right)\omega_{s}\sin\phi\sin\delta } $$

With:

$$ \omega'_{s} = \min \left[ \arccos(-\tan\phi\tan\delta); \arccos(-\tan\phi_\beta\tan\delta) \right] $$

Where:

- **$\bar{R}_{b}$:** monthly mean geometric factor.
- **$\phi$:** geographic latitude.
- **$\beta$:** module tilt.
- **$\delta$:** solar declination.
- **$\omega_s$:** horizontal hour angle.
- **$\omega'_s$:** hour angle of the tilted plane.
- **$\phi_\beta$:** effective latitude of the plane facing the equator: $\phi - \beta$ if $\phi \ge 0$ and $\phi + \beta$ if $\phi < 0$.

This factor corrects the beam component according to the actual geometry of the photovoltaic array.

#### Plane with any azimuth

The closed expression above is valid only for planes facing the equator. The project plane has an azimuth of $@@AZIMUTH@@^\circ$ and the method must hold for any orientation.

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

<!-- The closed expression is kept as a reference for the orientation facing the equator and as an internal check of the hourly procedure (section «Verification of results»). -->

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

### Direct normal irradiation

The mean daily direct normal irradiation $(\bar{H}_{bn})$ is obtained from the same hourly distribution, dividing the hourly beam irradiance on the horizontal by the cosine of the zenith angle at each hour with the Sun above the horizon:

$$ \bar{H}_{bn} = \sum_{\omega=-\omega_s}^{\omega_s} \frac{I_b(\omega)}{\cos\theta_z(\omega)}\,\frac{d\omega}{15} \quad [kWh/m^2\cdot day] $$

Where:

- **$\bar{H}_{bn}$:** mean daily direct normal irradiation (daily DNI).
- **$I_b$:** hourly beam irradiance on the horizontal.
- **$\cos\theta_z$:** cosine of the zenith angle; the hours with $\cos\theta_z$ below the declared minimum are not integrated.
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

To identify the optimum and show the sensitivity of the resource to orientation and tilt, a full parametric sweep was made $(@@SWEEP_TILT_MIN@@^\circ \le \beta \le @@SWEEP_TILT_MAX@@^\circ;\ @@SWEEP_AZ_MIN@@^\circ \le A < @@SWEEP_AZ_MAX@@^\circ)$ with the same transposition model. The results are shown in the irradiation disc of Figure @@FIG_DISC@@.

![](./assets/irradiation_disc.png){ width=65% }

::: {custom-style="Anexo"}
Figure @@FIG_DISC@@. Irradiation disc calculated with the data of this report. The star marks the adopted configuration.
:::

The sweep gives an annual optimum of $\bar{H}_{T,\text{opt}} = @@POA_OPTIMUM@@\text{ kWh/m}^2\cdot\text{day}$ for $\beta \approx @@TILT_OPTIMUM@@^\circ$ and $A = @@AZIMUTH_OPTIMUM@@^\circ$. The adopted configuration reaches $\bar{H}_T = @@POA_DAILY@@\text{ kWh/m}^2\cdot\text{day}$, a relative utilization of:

$$ P = \frac{@@POA_DAILY@@}{@@POA_OPTIMUM@@} \cdot 100 = @@UTILIZATION_PCT@@\;\% $$

@@CLAUSE_TILT_REASON@@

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
| **Relative to $A = @@AZIMUTH_EQUATOR@@^\circ$ $[\%]$** | @@ROW_AZIMUTH_SENS_RELATIVE@@ |

The results show the influence of the orientation on the available resource: the project azimuth $(A = @@AZIMUTH@@^\circ)$ @@AZIMUTH_EFFECT@@ with respect to the orientation facing the equator $(A = @@AZIMUTH_EQUATOR@@^\circ)$.

Regarding tilt, annual irradiation stays within $@@PLATEAU_TOLERANCE_PCT@@\;\%$ of the maximum between $\beta = @@PLATEAU_TILT_MIN@@^\circ$ and $\beta = @@PLATEAU_TILT_MAX@@^\circ$.

@@CLAUSE_TILT_CHOICE@@

Finally, the sensitivity analysis shows that a variation of albedo between $\rho = @@ALBEDO_SENS_MIN@@$ and $\rho = @@ALBEDO_SENS_MAX@@$ changes the annual irradiation on the collector plane by about $@@ALBEDO_EFFECT_PCT@@\;\%$.

<!--
### Verification and comparison of results

To validate both the calculation algorithm and the representativeness of the adopted meteorological database, two independent verifications were made:

#### 1. Internal consistency of the transposition algorithm
For the particular case of due North orientation $(A = 0^\circ)$, the hourly integration used for planes with non-zero azimuth reproduces the closed analytical formulation of Liu and Jordan with a mean annual deviation of only $@@CLOSED_FORM_DEVIATION_PCT@@\;\%$ in $\bar{H}_T$, confirming the mathematical consistency of the numerical procedure.

#### 2. Sensitivity to alternative meteorological sources
Finally, the annual irradiation on the design plane $(\beta = @@TILT@@^\circ,\ A = @@AZIMUTH@@^\circ)$ was assessed with different climate databases available for the site and compared with the internal transposition algorithm of PVGIS:

| **Meteorological database and transposition method** | $\bar{H}$ $[\text{kWh/m}^2\cdot\text{day}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{day}]$ | $\bar{H}_T$ $[\text{kWh/m}^2\cdot\text{year}]$ | **Difference vs. adopted $[\%]$** |
| :--- | :---: | :---: | :---: | :---: |
| **@@DATA_SOURCE@@ (own model, adopted)** | @@ROW_COMPARE_ADOPTED@@ |
| @@DATA_SOURCE@@ (PVGIS hourly transposition) | @@ROW_COMPARE_PVGIS@@ |
| NASA POWER (own model) | @@ROW_COMPARE_NASA@@ |

@@CLAUSE_SOURCE_COMPARISON@@
-->
