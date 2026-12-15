# Findings

Internal technical findings. External facts with sources go to `knowledge/research/` instead.

## FND-001 Wind suction against module capacity
- Context: wind module. Impact: a selected PV module may not cover edge suction with its catalogue rear load.
- Limitation: certified clamping loads were not obtained. Solution: the report states it; the engineer decides.

## FND-002 Structural allowance unknown
- Context: tilt feedback. Impact: tilt is never changed automatically until the admissible uplift is entered.
- Solution: parameter `tilt_policy.max_structure_uplift_kn`.

## FND-003 Weather data must follow the plane
- Context: solar resource. Impact: changing tilt or azimuth needs new data for that plane.
- Solution: the module requests it and caches the response; offline runs fail rather than reuse another plane.

## FND-004 Fixed images drift from the calculation
- Context: report figures. Impact: static diagrams kept old values after a design change.
- Solution: figures that carry values are drawn from code.

## FND-005 Floating point noise in clipping
- Context: inverter selection. Impact: a comparison of two zero clipping values failed by 1e-13.
- Solution: tolerance in the test.

## FND-006 Heuristic privacy check
- Context: publishing. Limitation: only known identity terms and file types are detected.
- Solution: add extra terms in the unversioned `private-terms.json` and review the file list before publishing.

## FND-007 A specification can cite a report that does not hold the matter
- Context: technical specification. Impact: a first draft pointed commissioning tests to a report without them.
- Solution: the reference was removed. Cross references between documents are not checked automatically.

## FND-008 Text extraction can shift table rows
- Context: studying a standard. Impact: a table of values by location was read one block out of place and stored as read.
- Solution: pages are now extracted in content order, and table or figure values stay unverified until checked.

## FND-009 A published table can carry a misprint

One value of a simplified pressure table (`table-5.13-2`) is far from the square-of-speed relation that every
other value of the table follows. It is stored as printed, with a note, and excluded by name in its test.

## FND-010 Printed page numbers are not PDF page numbers

Some extracted panel figures pointed to the page number printed in the chapter instead of the page of the file.
They were corrected by checking the figure title on the page. Source references are always pages of the file.

## FND-011 Correct numbers are not a complete transcription

An independent review against the page images found no wrong value in the grids, but found missing zone
dimensions, applicability limits, load combination exceptions, rows of a cross reference and a note that
understated a difference between a figure and its expression. A table is checked for its notes and drawings,
not only for its numbers.

## FND-012 A geometry can fall outside the range of the free roof figures

The net pressure figures for free roofs are limited by the ratio of mean height to plan dimension along the wind.
A narrow row of modules raised well above ground can be far outside it. The wind module does not check this range.

## FND-013 A brief for outside agents carried the site location

Published numeric values included coordinates. The brief now leaves out the namespace of values that locate the
project; any new namespace of that kind must be added to the same filter.

## FND-014 Generic engine, specific engineering

Running invented projects of other installations showed that placement ignores row spacing, shading and wind have a
single method, the electrical design is three phase only and several reports keep the wording of one structure and
country even with neutral data.

## FND-015 A first 2D CFD trial is feasible but is not a design method

A generic inclined plate above the ground solves in minutes in serial. With uniform inflow, one mesh and residual
targets not fully met, the values only illustrate the flow; they validate no coefficient.

## FND-016 A load rated at its output draws more from the supply

The metering current was calculated from the rated power of the load with unity power factor. With a declared
conversion efficiency and power factor the supply current is higher by the inverse of their product. Fixed in US-025.

## FND-017 Secondary material suggests a wider yearly variability

Material copied from another harness, pending review, gives a root-sum-of-squares P90 method that matches the
production module, and ranges of interannual irradiance variability that depend on the climate. A project assumption
below the range of its climate makes P90 optimistic (CHG-041).

## FND-018 One missing method stops most installations before production

Production needs the incidence and obstacle losses, and only the existing structure has a method for them (CHG-045).

## FND-019 The incidence loss does not depend on the mounting

It follows from the plane and the radiation, so it was separated from the obstacle study, which keeps its own method.
A published output must carry a value, so an obstacle loss nobody evaluated is published as zero together with its
basis, and production shows no row for it.

FND-020: (the zero obstacle loss of FND-019 is no longer published) passing tests and golden files did not reveal false statements or unsafe selections in new modules and wording; a golden only protects the project it records. A read-only audit of new calculations and rendered example reports did.

## FND-021 The harness agrees with pvlib in the year, not month by month
On three examples the annual energy is within 3.3 % of pvlib and within 0.9 % on the same irradiation. The months differ by up to 6.6 % because the sky is isotropic, the clipping of the mean day cannot see peaks, and the thermal loss was taken at a mean irradiance (corrected, CHG-147). Details and figures in `docs/validation.md`; open items CHG-148 to CHG-152.

## FND-022 Ten invented sites against pvlib (December 2026)
Ten copies of the examples at different sites and scales (37 N to 64 N, 34 S, 1 N, plants from 7 to 1100 kWp), with real PVGIS ERA5 radiation. With the inverter selection in range (DC/AC of at least 0.9) the annual energy is within 1 % of pvlib on the same irradiation at the three plants with a clear sky (Seville, Atacama, Mumbai). Four failures found and what they were: the database of the examples was retired (CHG-154); a configuration that cannot be strung aborted the run (CHG-155); without a minimum DC/AC the selection adopted an oversized inverter and the energy went 20 to 40 % above pvlib, which models the part-load loss (CHG-156); and the checking tool wrongly shaded a roof without rows (CHG-157). At 64 N the example's rows spaced for 2 h from noon are impossible in winter and the engine says so.

## FND-023 Ten sites, both harnesses, one coordinator (December 2026)
The ten invented sites were run through `pv-harness`, handed by the coordinator to `modeler3d-harness`, modelled and exported (SolidCraft, STEP, IFC, BIMCraft), and the energy was compared with pvlib. Annual energy on the same irradiation: -3.4 % to +1.0 %. Fixed: inverter selection ignored the string window (CHG-158); the `cad-bim` handover failed without a wind study (CHG-159); the 3D ignored the second roof slope (modeler3d CHG-036); the intake schema gave a false warning (modeler3d CHG-037); the coordinator did not see a hidden project file (coordinator CHG-007) and had no way to carry invented data in a fictitious project (CHG-008); the examples gave a 6 m mount height to ground fields. Open: CHG-160 to CHG-164.

## FND-024 Ground mounted wind coefficients are large for single module rows (December 2026)

With CIRSOC 102-2025 article 4.5.5, a small array (four rows, every row in zone 2) with one module in portrait per row (Lc = 1.9 m) at 30° and a natural frequency of 2.4 Hz (Ns ≈ 0.1) gets GCgn = 4.6 static + 4.2 dynamic = 8.8 on a module at 1 % damping. At V = 45 m/s that is about 8 kPa, far above the rear test load of a common module (2400 Pa / 1.5). The dynamic part dominates below Ns = 0.2 and only falls with a higher frequency, more damping (√(0.01/β)) or a larger effective area; article 6.4.5 allows a wind tunnel test down to 65 % of these values. The example now shows this as an open matter instead of hiding it.

## FND-025 What a reference PV project showed the harness did not check (December 2026)

A read-only review of a delivered reference project (the format every PV project of the user will follow) found its
arithmetic right and its criteria incomplete. The harness already covered the hot Vmp coefficient, the conductor
temperature of the DC drop, the TT/TN families and the inverter comparison. It missed: a TT arrangement bonded to the
supply earth (really TN), an AC drop taken at 20 °C, the bifacial gain of the design current (fixed, CHG-228); the
tie feeder fed from both ends, derating for covered trays, the justification of the equipment against alternatives,
arc fault detection and RCD type, the acceptance tolerance and the minimum load of a zero-export design (CHG-229 to
CHG-234). Most inconsistencies of the reference came from the same value typed by hand in several documents, which a
single set of inputs avoids.

## FND-026 How a real job is delivered (December 2026)

A second read-only review of the reference job, now close to delivery, showed what the harness lacked to deliver it
alone: the memos live in an editable tree with one folder per memo (figures, cover metadata, index and the client's
Word template, plus the project file of the Markdown editor), and an issue script turns them into Word and PDF with
the client code in the file names and the headers, copies drawings and reference documents and blanks the client copy
of the quotation sheet. The client's Word template numbers its headings, so the Markdown must not; it styles figure
captions as `caption`, while the harness used `Anexo` (an annex heading in that template), and pandoc printed the
alternative text of every figure as a second caption. All three are handled when the editable tree is written
(CHG-235). The structural data sheet, the chapters of the specification and the quotation sheet remain (CHG-236 to
CHG-238).

## FND-027 The specification only reads the wind of an existing structure (December 2026)
Running the specification on the `ground-mounted` example (CHG-239) showed that it takes its wind loads and the rear
test load of the module from `wind-action` only. `ground-wind` publishes pressures per module (`ground_wind.module_check`)
and no global uplift, so a ground-mounted specification states the wind as not studied although it was. CHG-241.

## FND-028 What the closed reference delivery says a PV project is (December 2026)
The user closed the reference job and asked to take it as the measure of every PV project. Read only; the copy is in
the coordinator's private project. What it delivers: three calculation memos (solar resource, electrical, energy
yield) and a data sheet for the structural engineer instead of a structural memo; seven drawings (three civil, four
electrical) in DXF, PDF and DWG; a specification split into the chapters of the client's tender template; a bill of
materials with measured quantities and the client's quotation sheet; everything issued with the client code in a
revision folder. The memos are short and prescriptive: no annexes, no table of closed outputs, no references; every
equation shows the substituted values and is followed by the meaning and value of each symbol; the structural memo of
an existing structure is left to the structural engineer, who receives the closed data of the generator, the working
assumptions, the open questions, the checks expected and what to return. The methods match the harness: cell
temperature with the NMOT model and a day rise, cold Voc with an irradiance margin, string bounds by floor and ceiling,
In >= 1.25 Ib and Ib <= In <= Iz, drop formula, tray fill below 40 %, loss cascade, P50/P75/P90 with the combined
uncertainty, linear degradation and the grid emission factor. Closed: CHG-236 and CHG-241. Open: CHG-244 to CHG-247.

## FND-029: the reference project against the golden delivery (2026-12-15)
With the 13 inputs of the owner the harness runs the reference project up to the production (economics left out: no
money inputs). The methods agree with the golden: specific yield 1473 kWh/kWp against 1452 (105.26 MWh / 72.5 kWp),
P90/P50 0.923 in both, PR 85.1 % against 83.3 %. The gap is the design data of the project, older than the golden
design: 60 modules and 37.5 kWp against 72.5 kWp, one 30 kW inverter against two of 60 kW, a 25 mm2 feeder against
4 x 35 mm2, and a meter the golden does not have (CHG-250). Clauses of the AEA cited in the owner's answer were
checked against the text: the voltage-drop limits are in 771.13 b) and the overload coordination in 771.19.2.1.

## FND-030: the grouping factor ignored how the feeders are laid (2026-12-15)
The AC feeder always took the column of cables bunched in air of IEC 60364-5-52 Table B.52.17 (0.80 for two
circuits). Two multicore cables on a ladder tray take 0.87 (0.88 on a perforated tray), so the reference feeder of
4 x 35 mm2 read Iz = 115 A and failed against its 125 A breaker, where the golden delivery passes. The feeder now
declares its `arrangement` (bunched, single_layer_surface, perforated_tray, ladder); bunched stays the default. With
the ladder tray the harness gives Iz = 125.1 A and the coordination holds. Comparison of the reference project with
the golden design loaded: annual energy 106.3 against 105.26 MWh (+1.0 %), P90 98.1 against 97.14 MWh, PR 84.7 %
against 83.3 %, 2973 MWh in 30 years in both; DC/AC 0.60, Voc in winter 701 V, AC drop 0.15 % in both.

## FND-031: the golden DC drops of the shorter strings do not follow from its own data (2026-12-15)
With the lengths, the resistivity at 60 C and the module current the golden FV-MC-02 states, S1 and S8 (10 mm2) give its
1.07 % and 1.06 %, but S2/S7 (6 mm2) give about 1.40 % against its 1.28 % and S3/S6 (4 mm2) about 1.65 % against its
1.42 %, above the 1.5 % limit. The harness therefore keeps 6 mm2 on S3 and S6; the DC compartment of the tray fills
8.6 % against 8.1 %. Lengths agree within 2 m; the bypass loss (0.18 %), the one-group-out fall (10 modules, 23 %) and
the AC compartment (19.3 %) agree. To be confirmed by the owner, who signs.

## FND-032: the tilt of the reference project was measured on the 3D model, the golden adopts 45° (2026-12-15)

The project inputs carried a tilt of 46.548°, measured on the 3D model of the support. The signed resource memo of the golden
adopts 45° (45°, 28° NNE) and its section drawing shows the module at 45°. With 45° the specific yield is 1465 kWh/kWp
against 1452 in the golden (0.9 %), the performance ratio 84.1 % against 83.3 % and P90/P50 0.923 in both. The input is a
design choice of the owner: the project now declares the 45° of the golden. The 3D model keeps its own geometry.
