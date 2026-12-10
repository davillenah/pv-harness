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

The site is located in a region with climate conditions suitable for photovoltaic applications.

@@SITE_FIGURE@@

## Geographic location

The geographic location is the set of reference coordinates used for all the astronomical and energy calculations of this report. The site parameters are detailed below:

* **Latitude $(\phi)$:** $@@LATITUDE@@^\circ (\text{@@LATITUDE_DMS@@})$
* **Longitude $(L_{loc})$:** $@@LONGITUDE@@^\circ \text{ } (\text{@@LONGITUDE_DMS@@})$
* **Standard meridian $(L_{ref})$:** $@@STANDARD_MERIDIAN@@^\circ \text{ } (\text{@@TIME_ZONE@@})$
* **Altitude above sea level:** $\approx @@ALTITUDE@@\;m$

## Photovoltaic array configuration

The geometric parameters and surrounding conditions detailed below are adopted to calculate the irradiation on the tilted plane.

These values define the orientation and physical configuration considered in all the calculations of this report.

- **Plane tilt $(\beta)$:** $@@TILT@@^\circ \text{ } (\text{adopted design value})$
- **Plane azimuth $(A)$:** $@@AZIMUTH@@^\circ @@AZIMUTH_CARDINAL@@ (\gamma \text{=} @@AZIMUTH_DUFFIE@@^\circ \text{in the Duffie–Beckman convention})$
- **Ground albedo $(\rho)$:** $@@ALBEDO@@ \text{ } (\text{adopted design value})$
@@CLAUSE_MOUNT_HEIGHT@@

The plan layout of the photovoltaic array and its orientation relative to geographic North are shown in the following figure.

![](./assets/azimuth_plane.png){ width=65% }

::: {custom-style="Anexo"}
Figure @@FIG_AZIMUTH@@. Azimuth of the collector plane relative to geographic North $(A = @@AZIMUTH@@^\circ)$.
:::

@@CLAUSE_AZIMUTH_BASIS@@

@@CLAUSE_AZIMUTH_SCOPE@@

## Physical parameters

The solar constant represents the mean energy flux from the Sun measured outside the atmosphere and is one of the fundamental parameters of the calculation models adopted.

- **Solar constant $(G_{sc})$:** $@@SOLAR_CONSTANT_W@@\;W/m^2$ $(@@SOLAR_CONSTANT_KW@@\;kW/m^2)$

The value of $@@SOLAR_CONSTANT_W@@\;W/m^2$ (Duffie and Beckman, 2013) is adopted, consistent with the one used in the formulation of the Collares-Pereira and Rabl and Liu and Jordan correlations used in this report. In the extraterrestrial irradiation equation it is used as $G_{sc} = @@SOLAR_CONSTANT_KW@@\;kW/m^2$, so the result is obtained directly in $kWh/m^2\cdot\text{day}$.

## Source of meteorological information

@@CLAUSE_SOURCE_ORIGIN@@

The tool delivers the accumulated monthly irradiation in $\text{kWh/m}^2\cdot\text{month}$; the mean daily value of each month is obtained by dividing that total by the corresponding number of calendar days (taking @@FEBRUARY_DAYS@@ days for February).

@@CLAUSE_SOURCE_BASIS@@

@@CLAUSE_SOURCE_PROCESSING@@

These values are the starting meteorological information used in the later calculations of atmospheric characterization and transposition to the tilted plane.

The monthly distribution adopted for this report is presented below.

| **Month** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** | **Annual avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\bar{H}$ [$\text{kWh/m}^2\cdot\text{day}$]** | @@ROW_GHI_SOURCE@@ |

*Note: The annual average ($@@GHI_DAILY@@\text{ kWh/m}^2\cdot\text{day}$) is the mean weighted by the number of days of each month ($@@GHI_ANNUAL_PRECISE@@\text{ kWh/m}^2\cdot\text{year}$).*
