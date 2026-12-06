# Design parameters

All inputs live in `projects/<project>/inputs/<module>.json` and are validated on load.

## Memos 05-W to 12
Each file in `inputs/` holds the parameters below and `output_text`, the Spanish wording that carries project data.
Wording may quote results with `{name}` fields.

| Module | Parameters |
|---|---|
| `shading-wallace` | `band_declinations_deg`, `reference_table` and `validation.table` (14 columns, 4 bands), `validation.vertices`, `module_groups`, `highlight_heights_m` (two, both studied by `shading`) |
| `inverter-selection` | `country`, `grid`, `load`, `losses`, `max_dc_ac`, `specification`, `inverters[]`, `configurations[]` |
| `dc-design` | `inverter_position`, `cable` (sections, ampacity, temperature factor, drop limit) |
| `ac-design` | `feeder`, `protection`, `metering`, `earthing_system`, `nominal_voltage_v` |
| `sizing-production` | `losses`, `thermal`, `uncertainty`, `exceedance`, `degradation`, `use`, `irradiance_database` |
| `economic-evaluation` | `money.capex`, `opex_annual`, `tariff`, `discount_rate` (null while unknown), `tariff_escalation` |
| `inverter-selection` (optional) | `load.efficiency`, `load.power_factor` of the main load at its supply |
| `sizing-production` (optional) | `use.demand`: `hours_per_year`, `consumption_low_kw`, `consumption_high_kw` of the main load |
| `regulatory-compliance` | `matrix` (requirements; each has a fixed `state` or a `check` with `met` / `unmet`), `verifications`, `sequence` |
| `consolidated-report` | `pending[]` (optional `when` condition), `sequence` |

`shading.design_height_m` selects the obstacle height that enters the production estimate.

## module-selection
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
| `conditions.nmot_ambient_c`, `nmot_irradiance_w_m2`, `stc_cell_c` | °C, W/m², °C | reference conditions of the NMOT test and of STC (defaults 20, 800, 25) |
| `candidates[].iec61730_class`, `bypass_diodes` | -, - | safety application class and number of bypass diodes (optional) |
| `candidates[].degradation_first_year_pct`, `degradation_annual_pct` | % | catalogue degradation (optional) |
| `candidates[].product_warranty_years`, `performance_warranty_years` | years | catalogue warranties (optional) |
| `output_text.check_names`, `output_text.standards` | text | names of the certifications and the reference list, when the market uses other standards than the defaults |
| `conditions.current_factor` | - | factor on Isc |
| `conditions.cold_cell_temperature_c` | °C | cell temperature of the cold clear case |
| `conditions.peak_irradiance_w_m2` | W/m² | peak irradiance |
| `conditions.system_voltage_v`, `alternative_voltage_v` | V | string limits |
| `conditions.load_safety_factor` | - | test load / design load |
| `candidates[]` | | catalogue data; `checks` take `yes`, `declared`, `pending`, `no` |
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
| `reference_case` | | published case used for verification |
| `method` | | numerical settings and sensitivity sweeps; `sweep_points`, `grid_points` are optional |

## array-layout
| Parameter | Unit | Meaning |
|---|---|---|
| `reference_module.length_m`, `width_m`, `power_w` | m, m, Wp | smaller module of option C |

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

Module test loads are `candidates[].rear_test_load_pa` and `front_test_load_pa` in module-selection.

## shading
| Parameter | Unit | Meaning |
|---|---|---|
| `obstacles[]` | m | vertical cylinders: position from the start of the structure and radius |
| `heights_m`, `estimated_heights_m` | m | obstacle tops studied and the expected range |
| `incidence_b0`, `min_cos_zenith` | - | ASHRAE coefficient and low-sun cut |
| `structure_height_m`, `distance_heights_m`, `low_sun_margin_deg`, `winter_declination_deg`, `groups` | m, deg, - | distance table and grouping |

## Plane losses (`site-losses`)
| Parameter | Meaning |
|---|---|
| `incidence_b0`, `min_cos_zenith` | ASHRAE incidence modifier and lowest sun height used. |
| `obstacle_loss_pct` | Loss by obstacle shade taken from a survey or another study; empty leaves it as an open matter. |

## Production
| Parameter | Meaning |
|---|---|
| `sizing-production.uncertainty.variability_source` | Source of the yearly irradiance variability. Without it P90 is an open matter. |

## Battery circuit (`battery-circuit`)
| Parameter | Meaning |
|---|---|
| `bus` | Nominal and lowest voltage of the battery bank. |
| `inverter_efficiency`, `controller_margin` | Used for the discharge and charge controller currents. |
| `protection`, `cable` | Margin and ratings of the protection; length, resistivity, drop limit and conductor options. |

## Supply checks (optional)
`ac-design.required_earth_resistance_ohm`: a requirement stricter than the electrical limit stays an open matter.
`ac-design.fault_voltage_factor` and `ac-design.transformer_impedance_tolerance_pct` are needed for the fault current to be an upper bound.
| Parameter | Meaning |
|---|---|
| `ac-design.supply_transformers[]` | `rated_kva` and `impedance_pct` of the transformers feeding the connection point. Their terminal fault current on an unlimited network is an upper bound; above `short_circuit_ka` it is an open matter. Three phase only. |
| `ac-design.supply_cable` | `length_m`, `resistance_ohm_km`, `reactance_ohm_km` from those transformers to the connection point; lowers the bound. |
| `inverter-selection.load.voltage_range_v` | Lowest and highest supply voltage the load accepts; a nominal site voltage outside it is an open matter. |

## Invented data
`project.json` may set `synthetic_data: true`: every report then says its data is invented and stays open.

`inverter-selection.min_dc_ac` (optional): a configuration below this DC/AC ratio is not eligible. Without it, an adopted configuration with a ratio below 1 stays an open matter. A configuration that removes modules the same inverters could take is left out of the comparison and named in a warning.

`solar-resource`: one generic wording per language, with no clauses by installation or country. `project.site_image` (optional) names a project image of the site in the assets of the module; the azimuth figure and the sequence diagram are drawn by the harness. A project may replace any generic sentence in `output_text.clauses` (`azimuth_basis`, `azimuth_scope`, `local_reference`, `mount_height`, `source_basis`, `source_comparison`, `tilt_choice`, `tilt_reason`).

`template_prefix` (project.json, optional): chooses a set of templates by prefix, e.g. `AR-`; a module without that set keeps its default template. `solar-resource` has `AR-template.es.md` and `AR-template.en.md` (the previous wording, kept for adjusting later).
