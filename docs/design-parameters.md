# Design parameters

All inputs live in `projects/<project>/inputs/<module>.json` and are validated on load.

## Memos 05-W to 12
Each file in `inputs/` holds the parameters below and `output_text`, the Spanish wording that carries project data.
Wording may quote results with `{name}` fields.

| Module | Parameters |
|---|---|
| `shading-wallace` | `band_declinations_deg`, `reference_table` and `validation.table` (14 columns, 4 bands), `validation.vertices`, `module_groups`, `highlight_heights_m` (two, both studied by `shading`) |
| `design-basis` | `geometry`, `conditions` (see the tables of `module-fit` and `module-selection` below, which describe them), `country`, `grid`, `load` (the last three optional) |
| `electrical-design.inverter` | `losses`, `max_dc_ac` with `max_dc_ac_source` (its origin: a standard or the declared design criterion), `specification`, `inverters[]`, `configurations[]` |
| `electrical-design.dc` | `cable` (sections, drop limit, `resistivity_ohm_mm2_m` of the copper at 20 °C, 0.016 to 0.019, brought to `conductor_temperature_c` with ρ20 (234.5 + T) / 254.5 of IEC 60228, `ambient_under_modules_c`, `wiring`: `series` by default or `leapfrog`, which needs `leapfrog_extra_m_per_module` (cable each jump adds per module; both ends of the string stand at the inverter), `installation`: `free_air`, `surface` or `adjacent_surface`); `extra_length_m`, `ampacity_30c_a` and `temperature_factor` are optional: empty, the extra length is the vertical run from `site.mount_height` to the inverter and the ampacity is read from `knowledge/standards/pv-cables` (120 C cable, 60 C base, factor above it); both ampacity values declared, they win; `inverter_position` only as a fallback when the layout does not declare one |
| `site-loads-foundations` | all sections optional; each declared design value carries its source: `snow` (`design_load_pa`, `source`), `corrosion` (`category`, `source`, `materials[]` of `part` and `material`), `foundation` (`kind`, `zones[]` with `name`, `installed`, `tested`, optional `tension_test_kn`, `lateral_test_kn`; optional `design_uplift_kn`, `design_lateral_kn` with `design_actions_source`; optional `action_factor` with `action_factor_source`; on the ground, without declared actions, each test is compared with the support actions of `ground-wind`), `water` (`drainage`, optional `flood_level_m` with `flood_level_source`, `live_height_m`, `freeboard_m`), `dynamic` (optional `lowest_frequency_hz`, `threshold_hz` with `threshold_source`, `response_name` and `response_value` with `response_source`; no response value without its source). The module capacity comes from `pv_module.mechanical` and `design.conditions.load_safety_factor`; nothing is assumed, a missing value is an open matter |
| `electrical-design.inverter` (optional, per inverter) | `anti_islanding_reference` and `dc_rcd_type`: short texts copied from the data sheet (1 to 120 characters); printed in the memo when declared, an open matter for the adopted inverter when not |
| `electrical-design.earthing` | `earthing_system`, `rcd_ma`, `touch_voltage_v`, `required_earth_resistance_ohm` (optional) |
| `electrical-design.ac` | `feeder` (a cable without `ampacity_a` needs `insulation` PVC or XLPE, `method` B1, B2, C, E or F, `ambient_c` and optionally `circuits` bunched: the ampacity is then read from `knowledge/standards/iec-60364-5-52`), `max_drop_source` (origin of the voltage-drop limit: a standard or the declared design criterion), `protection` (breakers, curve, short circuit, `conventional_current_factor` I2/In of the breaker, `overload_limit_factor` I2/Iz allowed and `overload_source` naming both standards: the check I2 ≤ factor × Iz is shown with its source), `metering`, `nominal_voltage_v` |
| `energy-yield.production` | `losses`, `thermal`, `uncertainty`, `exceedance`, `degradation`, `use`, `irradiance_database` |
| `economic-evaluation` | `money.capex`, `opex_annual`, `tariff`, `discount_rate` (null while unknown), `tariff_escalation` |
| `design-basis` (optional) | `load.efficiency`, `load.power_factor` of the main load at its supply |
| `design-basis` (optional) | `grid.export_limit_kw` (kW, not negative) and `grid.export_response_s` (s, not negative) of an exporting project; published inside `grid.profile` only when declared; optional `grid.export_limit_source` (text of 1 to 200 characters, the document the limit comes from) is printed with the limit, and without it the report says the source is not declared and the export-limit open matter says so. An exporting project always keeps an open matter in `electrical-design` for the export controller with fail-safe limit, which no input specifies. An export project that declares neither keeps an open matter in `inverter-selection` and `ac-design` and no compliance statement is made |
| `design-basis` (optional) | `posts`: `along_offsets_m` (list of metres from the centre of each table along its rows), `embedment_m` (not negative), `section` (`circular`, `square` or `rectangular`) with its measures (`diameter_m`, `side_m`, or `width_m` and `height_m`), optional `wall_m`, and the `source` of the declaration (text of 1 to 200 characters). Published as `structure.posts` only when declared, without the source; nothing is calculated from it |
| `energy-yield.production` (optional) | `use.demand`: `hours_per_year`, `consumption_low_kw`, `consumption_high_kw` of the main load |

`shading.design_height_m` selects the obstacle height that enters the production estimate.

## module-fit
`inputs/module-fit.json` holds only `candidates[]`: the catalogue of candidate modules, which `module-fit` (FV-MC-02) owns. The module validates it and publishes it as `catalogue.modules`; it lays every candidate out on the structure of `design-basis`, in every orientation, and publishes the measures as `fit.modules`. It selects nothing.

| Parameter | Unit | Meaning |
|---|---|---|
| `candidates[]` | | catalogue data; `checks` take `yes`, `declared`, `pending`, `no` |
| `candidates[].id`, `brand`, `model`, `technology` | text | identification |
| `candidates[].pmax_w`, `length_m`, `width_m`, `thickness_m`, `weight_kg` | W, m, m, m, kg | rated power and dimensions that decide the fit |
| `candidates[].voc_v`, `vmp_v`, `isc_a`, `g_pmax_pct`, `g_voc_pct`, `nmot_c`, `max_voltage_v` | | electrical data read by `module-selection` |
| `candidates[].rear_test_load_pa`, `front_test_load_pa`, `test_load_pa` | Pa | catalogue test loads, read by `module-selection` and the wind study |
| `candidates[].iec61730_class`, `bypass_diodes` | -, - | safety application class and number of bypass diodes (optional) |
| `candidates[].degradation_first_year_pct`, `degradation_annual_pct` | % | catalogue degradation (optional) |
| `candidates[].product_warranty_years`, `performance_warranty_years` | years | catalogue warranties (optional) |

The structure (`geometry`, with its `structure_allowance` and `row_spacing`) is read from `design-basis`; the tilt from `array.tilt`.

## module-selection
The `geometry` and `conditions` tables below are inputs of `design-basis` (FV-MC-00); `module-selection` (FV-MC-03) reads them together with `catalogue.modules` and `fit.modules` of `module-fit`. It does not place modules: the fit belongs to `module-fit`, the layout and `layout.configuration` to `array-layout`.

| Parameter | Unit | Meaning |
|---|---|---|
| `geometry.available_length_m` | m | usable length of the structure |
| `geometry.available_width_m` | m | usable width |
| `geometry.module_gap_m` | m | gap between modules |
| `geometry.max_overhang_per_side_m` | m | admitted lateral overhang |
| `geometry.max_rows` | - | maximum rows across |
| `geometry.modules_removed_for_structure` | - | extra positions removed by hand |
| `geometry.structure_allowance.end_clearance_min_m` | m | free length at each end |
| `geometry.structure_allowance.rail_segment_max_m` | m | longest rail segment |
| `geometry.structure_allowance.expansion_break_gap_m` | m | gap at an expansion break |
| `geometry.structure_allowance.walkway_count`, `walkway_width_m` | -, m | maintenance passages |

The allowance values are preliminary engineering judgement; confirm them with the mounting manufacturer.
| `conditions.ambient_max_c`, `ambient_min_c` | °C | design temperatures |
| `conditions.irradiance_w_m2` | W/m² | irradiance for cell temperature |
| `conditions.voc_irradiance_margin_pct` | % | extra Voc at low temperature for irradiance above 1000 W/m² (default 0) |
| `conditions.inverter_vdc_max_v` | V | lowest maximum DC input voltage of the equipment; cold Voc above it makes a module ineligible (optional) |
| `conditions.design_load_front_pa`, `design_load_rear_pa` | Pa | design loads of the site; a module is eligible only if test load / `load_safety_factor` covers them (optional) |
| `conditions.mounting_temperature_rise_c` | °C | extra cell temperature of a poorly ventilated mounting (default 0) |
| `conditions.thermal_model` | - | `nmot` (datasheet NMOT, default) or `sapm` (heat-loss set of the mounting, `shared/thermal_sets.json`) |
| `conditions.thermal_set` | - | `open_rack`, `close_mount` or `insulated_back`; when empty the set follows the mounting if it has a default |
| `conditions.wind_speed_m_s` | m/s | design wind speed at the modules for the `sapm` model (default 1: low wind is the hot case) |
| `conditions.thermal_coefficients` | - | own SAPM coefficients `a`, `b`, `dt_c`, `source`, replacing a named set |
| `conditions.nmot_ambient_c`, `nmot_irradiance_w_m2`, `stc_cell_c` | °C, W/m², °C | reference conditions of the NMOT test and of STC (defaults 20, 800, 25) |
| `output_text.check_names`, `output_text.standards` | text | names of the certifications and the reference list, when the market uses other standards than the defaults |
| `conditions.current_factor` | - | factor on Isc |
| `conditions.cold_cell_temperature_c` | °C | cell temperature of the cold clear case |
| `conditions.peak_irradiance_w_m2` | W/m² | peak irradiance |
| `conditions.system_voltage_v`, `alternative_voltage_v` | V | string limits |
| `conditions.load_safety_factor` | - | test load / design load |
| `score_matrix` | | legacy matrix kept for downstream memos; it does not drive the selection |

## solar-resource
| Parameter | Unit | Meaning |
|---|---|---|
| `location.latitude`, `longitude`, `standard_meridian` | deg | site |
| `array.tilt`, `azimuth` | deg | adopted plane (azimuth from north, clockwise) |
| `array.albedo` | - | ground reflectance |
| `array.structure_bearing` | deg | axis of the structure |
| `solar_constant_kw` | kW/m² | solar constant |
| `meteo.pvgis.endpoint`, `database` | - | horizontal and in-plane series are fetched and cached |
| `meteo.ghi_nasa`, `ghi_annex` | kWh/m²·day | twelve monthly values each, typed in |
| `meteo.precipitation_mm`, `precipitation_source` (optional) | mm | twelve monthly mean precipitations with their source; with `ambient_temperature_c` they give the Köppen-Geiger type (`shared/climate.py`); without them the climate classification is an open matter |
| `reference_case` | | published case used for verification |
| `method` | | numerical settings and sensitivity sweeps; `sweep_points`, `grid_points` are optional |

## array-layout
| Parameter | Unit | Meaning |
|---|---|---|
| `reference_module.length_m`, `width_m`, `power_w` | m, m, Wp | smaller module of option C |

`inverter_position` (optional): `ratio_of_length` (0 to 1 along the reference structure from its start), `description`, `height_m`. The layout owns where the inverters stand and publishes `layout.inverter_position`; `electrical-design` (part II) reads it for the DC cable length.

Structure, module and configuration are received from earlier modules.

## wind-action
| Parameter | Unit | Meaning |
|---|---|---|
| `climate.*` | m/s, - | basic speed and CIRSOC factors |
| `site.structure_height_m`, `module_rise_m` | m | height of the surface |
| `exposure.adopted`, `heights_m`, `categories` | -, m | exposure coefficient table |
| `coefficients.<tilt>.<zone>` | - | net pressure coefficients (max, min open, min blocked) |
| `fixing.*` | - | friction, accessory load, clamping and safety factor |
| `tilt_policy.max_structure_uplift_kn` | kN or null | uplift admitted by the structure; null disables automatic tilt changes |

Module test loads are `candidates[].rear_test_load_pa` and `front_test_load_pa` in module-fit.

## shading
| Parameter | Unit | Meaning |
|---|---|---|
| `obstacles[]` | m | vertical cylinders: position from the start of the structure and radius |
| `heights_m`, `estimated_heights_m` | m | obstacle tops studied and the expected range |
| `incidence_b0`, `min_cos_zenith` | - | ASHRAE coefficient and low-sun cut |
| `structure_height_m`, `distance_heights_m`, `low_sun_margin_deg`, `groups` | m, deg, - | distance table and grouping |

## Plane losses (`energy-yield.site`)
| Parameter | Meaning |
|---|---|
| `incidence_b0`, `min_cos_zenith` | ASHRAE incidence modifier and lowest sun height used. |
| `obstacle_loss_pct` | Loss by obstacle shade taken from a survey or another study; empty leaves it as an open matter. |

## Production
| Parameter | Meaning |
|---|---|
| `energy-yield.production.uncertainty.variability_source` | Source of the yearly irradiance variability. Without it P90 is an open matter. |

## Battery circuit (`battery-circuit`)
| Parameter | Meaning |
|---|---|
| `bus` | Nominal and lowest voltage of the battery bank. |
| `inverter_efficiency`, `controller_margin` | Used for the discharge and charge controller currents. |
| `protection`, `cable` | Margin and ratings of the protection; length, resistivity, drop limit and conductor options. |

## Supply checks (optional)
`electrical-design.earthing.required_earth_resistance_ohm`: a requirement stricter than the electrical limit stays an open matter.
`electrical-design.dc.cable.bifacial_current_gain_pct` with `bifacial_current_gain_source` (optional): rear-side increase of the module short-circuit current of a bifacial module (IEC 62548-1, from the bifaciality of the datasheet and the rear irradiance of the site); it raises the DC design current and the reverse current. Omitted: monofacial.

`electrical-design.dc.cable.sun_exposed` and `electrical-design.ac.feeder.sun_exposed` (optional, `true` or `false`, default `false`): the string cables or the AC feeder run directly exposed to solar radiation (outside the shade of the modules, on an open tray). The ampacity then carries the additional factor of AEA 90364-7-771, 771.16.2.3.2, read from `knowledge/standards/aea-90364-7-771` (0.85, pending review), and the memo states it. The symmetry factor of the same clause applies only to cables in parallel, which the AC feeder of this harness does not model (see CHG-247).
`electrical-design.earthing.masses_on_supply_earth` (survey fact, true or false): with a TT arrangement, masses bonded to the earth of the supply neutral make the arrangement TN; it stays an open matter until the survey defines it.
`electrical-design.ac.fault_voltage_factor` and `electrical-design.ac.transformer_impedance_tolerance_pct` are needed for the fault current to be an upper bound.
| Parameter | Meaning |
|---|---|
| `electrical-design.ac.supply_transformers[]` | `rated_kva` and `impedance_pct` of the transformers feeding the connection point. Their terminal fault current on an unlimited network is an upper bound; above `short_circuit_ka` it is an open matter. Three phase only. |
| `electrical-design.ac.supply_cable` | `length_m`, `resistance_ohm_km`, `reactance_ohm_km` from those transformers to the connection point; lowers the bound. |
| `electrical-design.ac.fault` (optional) | Data of the short-circuit check of FV-MC-02: `breaking_capacity_ka` (Icu of the inverter and generation breakers, catalogue), `clearing_time_s` (≤ 5 s, breaker curve), optional `let_through_a2s` (I²t of a current-limiting breaker, its curve; otherwise Ik² t), `conductor_material` (`copper`, `aluminium`) and `insulation` (`PVC`, `XLPE`) of the feeder, and the network contribution: `available_ka` with `available_source` (given by the utility) or, without it, the bound of `supply_transformers` with `fault_voltage_factor` and `transformer_impedance_tolerance_pct`. The total current adds every inverter (`inverter_fault_factor` × rated current) and is checked against the breakers and `short_circuit_ka`; the feeder against S ≥ √(I²t)/k, k from `shared/adiabatic.py`. Without these data the check stays an open section. |
| `electrical-design.ac.selectivity` (optional) | `limit_ka` (selectivity limit Is of the head breaker / generation breaker pair, from the manufacturer's table) and its `source`; with `fault` it is checked Ik ≤ Is (total selectivity). |
| `electrical-design.ac.raceways[]` (optional) | `name`, `kind` (`conduit` with `inner_diameter_mm`, or `tray` with `width_mm` and `depth_mm`), `cables[]` (`diameter_mm` outer, from the catalogue, and `count`), `fill_limit_pct` and `limit_source` of the applicable regulation; the fill Σπd²/4 over the useful section is checked against the limit. |
| `electrical-design.ac.communications` (optional) | `monitoring_link`, `fieldbus`, `meter`, `meter_class`, `response_time_s` (export control, catalogue) and `required_response_time_s` with `requirement_source` (utility). |
| `electrical-design.earthing.lightning` (optional) | Risk R1 of IEC 62305-2 for one zone (`shared/lightning.py`, factors in `lightning_sets.json` from a secondary source, R-089): `flash_density_km2_year` with its source, `structure` (`length_m`, `width_m`, `height_m`), `location` (CD), `line` (`length_m`, `installation`, `type`, `environment`, `shield`, `withstand_kv`, `connection`), `protection` (`lps`, `touch[]`, `touch_line[]`, `bonding`), `zone` (`surface`, `fire_measures`, `fire_risk`, `special_hazard`, `structure_type`, `occupancy` = nz/nt · tz/8760), optional `tolerable_r1`, and with an external LPS `separation` (`lps_class`, `down_conductors`, `material`, `length_m`, `clearance_m`). Every key is one of the table rows. |
| `design-basis.load.voltage_range_v` | Lowest and highest supply voltage the load accepts; a nominal site voltage outside it is an open matter. |

## Invented data
`project.json` may set `synthetic_data: true`: every report then says its data is invented and stays open.

`electrical-design.inverter.min_dc_ac` (optional): a configuration below this DC/AC ratio is not eligible. Without it, an adopted configuration with a ratio below 1 stays an open matter. A configuration that removes modules the same inverters could take is left out of the comparison and named in a warning.

`electrical-design.inverter.sensitivity_ratios` (optional): increasing DC/AC ratios (0.5 to 2) of the sensitivity table; default 1.10, 1.15, 1.20, 1.25, 1.30. Each ratio is met with a whole number of the adopted inverter model.

`solar-resource`: one generic wording per language, with no clauses by installation or country. `project.site_image` (optional) names a project image of the site in the assets of the module; the azimuth figure and the sequence diagram are drawn by the harness. A project may replace any generic sentence in `output_text.clauses` (`azimuth_basis`, `azimuth_scope`, `local_reference`, `mount_height`, `source_basis`, `source_comparison`, `tilt_choice`, `tilt_reason`).

`template_prefix` (project.json, optional): chooses a set of templates by prefix, e.g. `AR-`; a module without that set keeps its default template. `solar-resource` has `AR-template.es.md` and `AR-template.en.md` (the previous wording, kept for adjusting later).

## tracker-geometry
Horizontal single-axis trackers on flat ground (installation mounting `tracker`). Formulas: Marion and Dobos for the rotation, pvlib (Anderson and Mikofski) for backtracking; see R-014 and R-016 in `knowledge/research/`.

| Parameter | Unit | Meaning |
|---|---|---|
| `axis_azimuth_deg` | ° | azimuth of the axis from north, 0 to 360 (180 and 0 are both a north-south axis) |
| `max_rotation_deg` | ° | rotation limit to each side, 30 to 90 |
| `backtracking` | - | true or false |
| `gcr` or `row_pitch_m` | -, m | exactly one: ground coverage ratio (0.05 to 1) or pitch between axes |
| `orientation` | - | `portrait` or `landscape`: which side of the module is across the axis |
| `modules_across` | - | modules side by side across the axis, 1 to 4 |
| `module_gap_m` | m | gap between modules |
| `tracker_length_m`, `end_clearance_m`, `drive_gap_m` | m | length of a tracker, clearance at each end, gap for the drive |
| `tracker_gap_m` | m | gap between trackers in a line |
| `available_length_m`, `available_width_m` | m | land along and across the axes |
| `axis_tilt_deg` | ° | tilt of the axis, positive downward toward the axis azimuth, 0 to 30 (default 0) |
| `cross_axis_slope_deg` | ° | ground slope across the axis for slope-aware backtracking, -20 to 20 (default 0) |
| `design_wind_speed_m_s`, `stow_rated_wind_speed_m_s`, `operating_wind_limit_m_s` | m/s | wind data of the project, reported and compared as data, never as a structural check (optional) |
| `stow_angle_deg` | ° | wind stow position, an input only: no wind calculation (optional; open matter when absent) |
| `stow_direction` | `east` or `west` | the side the tracker faces in its stow position (optional). A project declares it; it is never assumed or deduced from the angle, and it needs `stow_angle_deg`. Without it the tracker publishes no `layout.placements` or `layout.high_edge_rise`. Refused for an east-west axis (it faces north or south) |
| `hours` | h | solar hours from noon for the rotation table (default -6 to 6) |

Publishes the field size (`layout.module_count`, `layout.dc_power`), the ratio of the irradiation on the tracker to that on the reference plane (`planes.loss`, `planes.monthly_ratio`) and the motion record `tracker.tracking`, which the inverter study uses to follow the moving plane. Not covered: vertical-axis and dual-axis trackers (no verified spacing criterion), residual diffuse shade, loads and foundation.

`energy-yield.production.emissions` (optional): `grid_factor_kg_kwh` (emission factor of the grid the energy displaces), its official `source` and `year`. FV-MC-03 then gives the avoided CO₂ of year 1 and of the service life as E · f / 1000 t; without it that section stays open. No typical value is used.

`energy-yield.production.losses` (optional pairs): `lid_pct` and `quality_pct` (light-induced degradation and power tolerance loss, from the module datasheet) with `module_source`; `unavailability_pct` and `auxiliary_pct` (outages and maintenance, own consumption) with `operation_source`. A declared pair enters the loss chain and closes its open aspect of FV-MC-03; its labels are required in `output_text.loss_labels` and `output_text.figure.short`.
Also optional, each on its own (CHG-263): `letid_pct` (light and elevated temperature induced degradation, 0 to 30 %, from the module datasheet, needs `module_source`), `snow_pct` (yearly snow loss of the site, 0 to 30 %) and `spectral_pct` (spectral effect, -5 to 30 %, negative is a gain), both with `site_source`. They act on the DC side of the chain and are said in the memo only when declared.
`energy-yield.production.cable_losses` (optional, CHG-262): `rated` (the DC and AC cable losses of the electrical design enter the chain as they are, at rated power) or `hourly` (each is multiplied by Σ P² / (P_rated Σ P) over the hours of the mean day of every month, the AC power clipped at the inverter rating). Absent, `rated`.

`energy-yield.production.low_light` (optional): `points`, one to four pairs [irradiance W/m², relative efficiency % of the STC one] below 1000 W/m² (IEC 61853-1 matrix or datasheet), and their `source`. The irradiance term of the PVGIS model, η_rel = 1 + k1 ln S + k2 (ln S)², is fitted to them (one point fits k1 only) and the annual low irradiance loss, 1 − Σ G η_rel / Σ G over the hourly irradiance of the mean days, enters the DC side of the loss chain (R-091). Labels `low_light` are required in `output_text`.

`energy-yield.production.inverter_curve` (optional): `points`, two to twelve pairs [load % of the AC rating, efficiency %] with rising load (datasheet, EN 50530 or CEC points), and their `source`, not blank. The inverter loss is then 1 − Σ P·η(P/P_ac) / Σ P over every hour of the mean day of every month, P being the DC power after the thermal and DC-side losses; without it the single catalogue efficiency holds at every load.

`energy-yield.production.module_faces` (optional): `monofacial` or `bifacial`, with `module_faces_source`. A monofacial module closes the bifacial gain; a bifacial one keeps it open until the rear irradiance model is implemented (CHG-219, R-092).

`energy-yield.production.use.monthly_demand_kwh` and `daily_profile_kw` (optional, with `demand_source`): twelve monthly consumptions of the site in kWh and the 24 hourly mean powers of the load in kW (solar time). FV-MC-03 then gives the monthly coverage (upper bound) and the hourly balance: the daily energy of each month is spread over the sinusoidal day centred on solar noon and compared hour by hour with the load, giving the self-consumed, surplus and grid energy per year.

`solar-resource.meteo.wind_speed_m_s` (optional): twelve monthly mean wind speeds at the site, 0 to 60 m/s, with `wind_source`. FV-MC-03 shows them as climate data; the thermal model does not use them.

## ground-wind (ground mounted fixed tilt arrays, FV-MC-04)

`climate`: `basic_speed_m_s` (V of the CIRSOC 102-2025 map or city table), `exposure` (B, C or D), `topographic_factor` (Kzt), `directionality_factor` (Kd, table 1.6-1), `ground_altitude_m` (for Ke) and their `source`. `structure`: `lower_edge_height_m`, `support_spacing_m` (along the row), `dead_load_kpa` (structure weight per plane area, modules excluded), `damping_ratio` (0.01 to 0.05), `panel_gap_m`, `row_opening_m` (largest opening along a row), `support_blockage_pct` (area blocked by supports below the lower edge over 4 Lc) and their `source`, all from the drawings and catalogue of the structure supplier. The chord, rows, spacing and row length come from the layout; the natural frequency from `site-loads-foundations.dynamic` (without it Ns = 0, the largest dynamic coefficients) and the snow from `site-loads-foundations.snow`. The module computes qh (eq. 1.13-1), checks the limits of article 4.5.5, gives GCgn and GCgm (figures 4.5-10 and 4.5-11), Fn and Mc for a module, a support span and a whole row, the strength combinations of Appendix B normal to the plane, the support actions and the module check against its test loads over the safety factor of the design basis.

`ground-wind.profile` (optional): `name`, `section_modulus_cm3`, `shear_area_cm2`, `inertia_cm4`, `yield_mpa`, `elastic_modulus_mpa`, `partial_factor` (γM0 of the steel code), `deflection_ratio` (L / ratio allowed), `per_row` (profiles sharing the chord of a row) and `source`. The rail is checked as a simple span between supports for bending, shear (EN 1993-1-1 6.2.5 and 6.2.6, secondary source R-048) and deflection. `ground-wind.clamps` (optional): `per_module`, `capacity_kn` (certified design tension of one clamp) and `source`; the net design suction on a module is shared equally by its clamps. `ground-wind.foundations` (optional): `per_support` (posts, each on its own foundation, under one support: 1 or 2), `post_spacing_m` (horizontal distance between the two posts; required with 2) and `source`. One post takes the net tension of 0.9 D + 1.0 W and the horizontal action of the support; two posts share them equally and take the moment $M_c$ as a couple of vertical forces. The actions on one foundation are compared with the tension and lateral tests of every zone that `site-loads-foundations` publishes in `foundation.checks`.

### Meter, feeder arrangement and strings per MPPT (CHG-250, FND-030, CHG-251)
- `electrical-design.ac.metering.export_control` (true or false, true when absent): without export control the
  service entrance has no meter nor current transformers; `ac.ct_ratio` is not published and the memo says why.
  The examples list the standard primaries up to 600 A (…/5 A).
- `electrical-design.ac.feeder.arrangement` (bunched, single_layer_surface, perforated_tray, ladder; bunched when
  absent): the column of IEC 60364-5-52 Table B.52.17 that gives the grouping factor of `circuits`.
- `electrical-design.inverter.inverters[].strings_per_mppt_used` (integer, at most `strings_per_mppt`): the strings
  the design connects to each MPPT; the data sheet value when absent.

## Commissioning protocol (`commissioning`, FV-PM-01, CHG-254)
| Parameter | Meaning |
|---|---|
| `reference` | Irradiance and cell temperature for which the expected string values are tabulated, and their `source`. |
| `tolerance` | Accepted deviation of the measured Voc and Isc, in percent, and their `source`. |
| `insulation.basis` | `voc_cold_max` (the highest string Voc at the lowest cell temperature, from FV-MC-02) or `voc_stc` with `factor` times the string Voc at STC: the system voltage that selects the test row. |
| `insulation.rows` | Test table in rising order: `up_to_v`, `test_voltage_v`, `min_mohm`; and its `source`. No row covering the system voltage blocks the issue. |

## Operation and maintenance manual (`operation-maintenance`, FV-OM-01, CHG-255)
| Parameter | Meaning |
|---|---|
| `tasks[]` | `group`, `task`, `applies_to` (modules, strings, inverters or system), `every_months`, `hours_per_unit` and `source`: the yearly hours are units × 12 / interval × hours. |
| `spares[]` | `item`, `applies_to`, `percent` of the units, `minimum` and `source`: the quantity is rounded up and never below the minimum. |

## Grid connection study (`grid-connection`, FV-MC-05, CHG-253)
| Parameter | Meaning |
|---|---|
| `network` | `short_circuit_ka` and `x_over_r` of the network at the point of connection, given by the utility, and their `source`. |
| `operation` | `power_factor` and `reactive_mode` (absorbing or injecting) of the inverters. |
| `limits` | `voltage_rise_pct`, optional `min_short_circuit_ratio`, and their `source`. |

The export power is the inverter rated power, or the export limit of `grid.profile` when it is lower.

## Bifacial gain (`energy-yield.production.bifacial`, CHG-256)
With `module_faces` `bifacial`, the section `bifacial` gives `bifaciality_pct` (module datasheet), `rear_shading_pct`
and `rear_mismatch_pct`, and their `source`. The rear irradiation is a first estimate with view factors
(`shared/bifacial.py`): albedo times the global irradiation seen with (1 + cos b) / 2 and reduced by the ground
coverage ratio of the rows, plus the sky diffuse with (1 - cos b) / 2. The gain enters the loss cascade on the DC
side as a negative loss with the label `bifacial`. Without the section the gain stays an open matter.

## Capacity test and monitoring (`capacity-test`, FV-PM-02, CHG-257)
| Parameter | Meaning |
|---|---|
| `reporting` | Irradiance and ambient temperature of the reporting conditions, and their `source`. |
| `acceptance` | `tolerance_pct`, `test_derate_pct` (soiling or other derate accepted during the test), `min_irradiance_wm2` and `days` of valid data, and their `source`. |
| `monitoring` | `accuracy_class` and its `source`; `sensors[]` with `quantity`, `per_mwp`, `minimum` and `source`: the count is the larger of the minimum and the rounded-up product with the array MWp. |

The expected AC power uses the NMOT model of the design basis, the DC and AC losses of FV-MC-02 and the inverter
efficiency, and is capped at the AC rating. A bifacial rear gain is not included in the expected value.

## Grid-connected storage (`storage-dispatch`, FV-MC-15, CHG-260)
`battery` gives `usable_kwh`, `power_kw`, `round_trip_pct` and their `source`. The dispatch runs hour by hour on the
mean day of each month (`production.mean_day`, published by the energy yield with the declared 24 h load), charging
from the PV surplus and discharging into the deficit, until the state of charge at midnight settles. Without a
declared 24 h load the module stops and says so.

## lender-model (FV-MC-16)

`debt`: `interest_rate` (yearly fraction), `tenor_years`, `target_dscr_p50` and `target_dscr_p90` (minimum coverage of the debt service, the P90 target not above the P50 one), `max_gearing` (largest share of the investment financed) and `source`. The investment, operating cost and tariff come from `economic-evaluation` (`economics.money`); while any is missing the model stays to be defined and blocks the issue of its memo.

## handover-register (FV-PM-03)

`certificates`: `modules` and `inverters` (lists of the certificates each must prove, for instance the IEC 61215 and IEC 61730 series for modules and IEC 62109 for inverters) and `source`. `warranty` (optional): `inverter_years` with its `source`; without it the inverter warranty stays to be defined. Module warranties come from the module datasheet. The register lists one row per module, in the order of the strings, and one per inverter, with empty columns for the serial number.

## inspection-test-plan (FV-PM-04)

`activities`: a list; each with `stage`, `activity`, `criterion`, `reference`, `point` (`H` hold, `W` witness, `R` review of records), `applies_to` (`modules`, `strings`, `inverters` or `system`), `record` and `source`. Each activity is repeated over its scope; the hold points are counted per unit.

## decommissioning-plan (FV-OM-02)

`streams`: one for each of `modules`, `inverters` and `cables`, with `destination`, `recovery_pct` and `source`. `cable_kg_per_m` (optional): mass per metre of run for each section as written in the cable list, with `cable_source`; a section without it leaves the cable mass to be defined. Module and inverter weights come from their datasheets.

## carbon-footprint (FV-MC-17)

`parts`: a list; each with `item`, `per` (`kwp`, `modules`, `inverters` or `system`), `kg_co2e` (embodied emissions per unit) and `source`. The lifetime energy and degradation come from the energy yield; the grid factor is `energy-yield.emissions`, published as `emissions.grid_factor`. Without it the carbon payback stays to be defined.

### site-loads-foundations: `geotechnical` (optional)

The geotechnical survey received from the specialist: `report` (its reference), `soil` (description), `source`, and optionally `groundwater_depth_m`, `allowable_bearing_kpa` and `aggressiveness`. It is stated as received, never derived; without it the survey is an open matter. Pull-out tests are the `foundation.zones` and hydrology the `water` section.

## glare-study (FV-MC-18)

`receptors`: a list; each with `name`, `kind`, `bearing_deg` (direction from the array to the receptor, clockwise from north), `elevation_deg` (apparent angle above the horizontal seen from the array) and `source`. `beam`: `tolerance_deg` (half-angle of the reflected beam that counts as reaching a receptor: sun size and surface spread) with its `source`. `step_minutes` (optional, 5 by default). Fixed arrays only; times in solar time.

### tracker-geometry: `terrain` (optional)

Blocks of trackers that follow the ground: `blocks` (each with `name`, `trackers`, `axis_slope_pct` along the axis, positive uphill towards the axis azimuth, and `cross_slope_deg`), with `max_axis_slope_pct`, `max_cross_slope_deg` and the `source` of those admissible slopes (the tracker manufacturer). Each block is checked against them and its backtracking is calculated with its own axis tilt and cross slope on the winter solstice.
