Once all the stages of the procedure are completed, the astronomical, meteorological and energy parameters obtained for each month can be brought together in a single presentation.

The following table summarizes the main variables involved and the final results used to determine the irradiation available on the adopted collector plane.

| **Parameter** | **Jan** | **Feb** | **Mar** | **Apr** | **May** | **Jun** | **Jul** | **Aug** | **Sep** | **Oct** | **Nov** | **Dec** | **Annual avg.** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$n$** | @@ROW_DAY_NUMBER_SUMMARY@@ |
| **$\delta$ $[^\circ]$** | @@ROW_DECLINATION@@ |
| **$\omega_{s}$ $[^\circ]$** | @@ROW_SUNSET_ANGLE@@ |
| **$N$ $[\text{h}]$** | @@ROW_DAY_LENGTH@@ |
| **$\bar{H}_{o}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_EXTRATERRESTRIAL@@ |
| **$\bar{H}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_GHI@@ |
| **$\bar{K}_{T}$** | @@ROW_CLEARNESS_INDEX@@ |
| **$\bar{H}_{d}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_DIFFUSE_HORIZONTAL@@ |
| **$\bar{H}_{b}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_BEAM_HORIZONTAL@@ |
| **$\bar{H}_{bn}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_BEAM_NORMAL@@ |
| **$\bar{R}$** | @@ROW_TRANSPOSITION_FACTOR@@ |
| **$\bar{R}_{b}$** | @@ROW_BEAM_FACTOR@@ |
| **$\bar{H}_{T}$ $[\text{kWh/m}^2\cdot\text{day}]$** | @@ROW_POA@@ |

The results show the seasonal behaviour of the solar resource at this latitude, with the maximum of the irradiation on the array plane in @@PEAK_MONTH@@ and the minimum in @@CRITICAL_MONTH@@.

The annual transposition factor of the adopted tilt is $@@TRANSPOSITION_FACTOR_ANNUAL@@$ with respect to a horizontal surface.

Annual averages of daily quantities are weighted by the number of calendar days of each month $(d_m)$. The geometric factor $\bar{R}_b$ is the effective value obtained by hourly integration (section *Plane with any azimuth*), whose annual average is weighted by the monthly horizontal beam irradiation:

$$ \bar{R}_{b,\text{annual}} = \frac{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}\,\bar{R}_{b,m}}{\sum_{m=1}^{12} d_m\,\bar{H}_{b,m}} $$

The seasonal evolution of global horizontal irradiation $(\bar{H})$ against the effective irradiation on the tilted plane $(\bar{H}_T)$ is shown in Figure @@FIG_MONTHLY@@.

![](./assets/monthly_irradiation.png){ width=80% }

::: {custom-style="Anexo"}
Figure @@FIG_MONTHLY@@. Monthly horizontal and collector plane irradiation.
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

The beam component is about @@BEAM_SHARE_PCT@@ % of the total annual irradiation on the collector plane.

The diffuse and ground-reflected components together provide close to @@DIFFUSE_SHARE_PCT@@ %, with the albedo adopted.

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
