# Validation against pvlib

`python tools/validate_pvlib.py [example ...]` runs the complete pipeline on a copy of an example and compares what the
harness published with pvlib, hour by hour. The harness works with the mean day of each month; pvlib receives the same
monthly irradiation as a year of 15 minute steps. pvlib is a reference implementation, not the truth, and the radiation
of the examples is invented: the figures compare methods, they say nothing about a site. `tests/unit/test_validate_pvlib.py`
keeps the agreement from getting worse (skipped when pvlib is not installed).

## The assumption the data cannot give
Monthly irradiation does not say how the clearness varies from day to day. The days of a month are spread with a fixed
standard deviation (`SPREAD` in the tool, 28 % of the monthly mean) and the month is rescaled to its exact value. The
peaks of the clipping and the diffuse fraction depend on it, so they are read as orders of magnitude only.

## Result for the three examples with a production study (December 2026)
| Module | What was compared | Result |
|---|---|---|
| MC-01 | declination, extraterrestrial irradiation, day length | up to 0.94 degrees, 1.6 %, 5 minutes: no effect |
| MC-01 | annual irradiation on the plane | 0.7 % below pvlib isotropic with the same diffuse fraction, 2.0 % below Perez, 0.2 to 0.4 % above Hay-Davies |
| MC-01 | month by month against Perez | from 6.6 % below (March, April) to 4.9 % above (July) |
| MC-05-F | shade between rows | 0.42 % against 0.50 % (ground), 0.175 % against 0.21 % (flat roof) |
| MC-05-S | incidence angle, ASHRAE b0 0.05 | 12 to 15 % less than pvlib with the same sky |
| MC-09 | cell temperature loss | 3.49 to 3.62 % against 3.56 to 3.63 % (was 3.27 to 3.47 % before CHG-147) |
| MC-09 | annual energy on the same irradiation | between 0.9 % below and 0.9 % above |
| MC-09 | annual energy with the Perez sky of pvlib | between 0.2 % above and 3.3 % below |

## What was corrected and what stays open
- Corrected (CHG-147): the thermal loss was taken at the mean irradiance of the day times a factor of 1.3 chosen by hand.
  It is now weighted by the hourly irradiance of the mean day, which removes the factor (`operating_irradiance_factor`
  stays as an optional scale, default 1). The golden files of `energy-yield` (formerly `sizing-production`) and what reads its energy must be
  regenerated with the reference project (`python -m tests.golden.update`).
- Open, each one needs a decision or data that the harness must not invent: anisotropic transposition (CHG-148),
  clipping from the variability between days (CHG-149), part-load efficiency of the inverter (CHG-150), diffuse fraction
  (CHG-151). Shade between rows and incidence angle stay inside the spread of the models and need no change.
- Not covered by either side: the electrical effect of partial shade on the bypass diodes, soiling, mismatch and
  degradation, which are inputs.
