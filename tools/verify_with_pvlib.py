"""Independent check of the solar calculations against pvlib. A tool for the maintainers, never part of the harness.

The harness runs on the standard library and numpy only; pvlib is used here as a second opinion on the physics:
declination and sunset angle, the irradiation on the plane of the array (transposition) and the cell temperature.
It reads the results of ``solar-resource`` from a project that has been run, so the project data never enters this file.

    python tools/verify_with_pvlib.py <project directory> [--tolerance-pct 3]

pvlib imports ``h5py`` for a turbidity table this check does not use; when ``h5py`` is not installed an empty stand-in
module is registered so that the rest of pvlib loads.
"""
import argparse
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
try:
    import h5py  # noqa: F401
except ImportError:
    sys.modules["h5py"] = types.ModuleType("h5py")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from pvlib import irradiance, solarposition, temperature  # noqa: E402

from pvharness.core.project import Project  # noqa: E402
from pvharness.shared import hourly, thermal  # noqa: E402

KLEIN_DAYS = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344)  # one representative day per month
YEAR = 2023


def _mean_day_pvlib(month, latitude, longitude, tilt, azimuth, albedo, model):
    """Daily irradiation on the plane, kWh/m2, with pvlib geometry and the same daily H and Hd of the harness."""
    omega_s = month["ws"]
    times = pd.date_range(f"{YEAR}-01-01", periods=24 * 60, freq="1min", tz="UTC") + pd.Timedelta(days=month["_doy"] - 1)
    sun = solarposition.get_solarposition(times, latitude, longitude)
    hour_angle = np.radians(sun["elevation"] * 0) + np.radians(
        15 * ((times.hour + times.minute / 60 + longitude / 15 + _equation_h(month["_doy"])) - 12))
    omega = np.degrees(np.arctan2(np.sin(hour_angle), np.cos(hour_angle)))
    up = (np.abs(omega) <= omega_s)
    a = 0.409 + 0.5016 * np.sin(np.radians(omega_s - 60))
    b = 0.6609 - 0.4767 * np.sin(np.radians(omega_s - 60))
    norm = np.sin(np.radians(omega_s)) - np.pi * omega_s / 180 * np.cos(np.radians(omega_s))
    rd = (np.pi / 24) * (np.cos(np.radians(omega)) - np.cos(np.radians(omega_s))) / norm
    ghi = np.where(up, rd * (a + b * np.cos(np.radians(omega))) * month["H"], 0.0) * 1000
    dhi = np.where(up, rd * month["Hd"], 0.0) * 1000
    zenith = sun["apparent_zenith"].to_numpy()
    cosz = np.cos(np.radians(zenith))
    dni = np.where((cosz > 0.05) & up, np.maximum(ghi - dhi, 0) / np.maximum(cosz, 0.05), 0.0)
    extra = irradiance.get_extra_radiation(times)
    total = irradiance.get_total_irradiance(tilt, azimuth, zenith, sun["azimuth"].to_numpy(), dni, ghi, dhi,
                                            dni_extra=extra.to_numpy(), albedo=albedo, model=model)
    return float(np.nansum(np.asarray(total["poa_global"])) / 60 / 1000)


def _equation_h(day):
    """Equation of time in hours (Spencer), to turn clock time into solar time."""
    g = 2 * np.pi * (day - 1) / 365
    minutes = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g)
                        - 0.040849 * np.sin(2 * g))
    return minutes / 60


def compare(solar_resource, tolerance_pct):
    """Rows of (month, harness value, pvlib value, difference %) and the verdicts."""
    inputs = solar_resource
    latitude, longitude = inputs["site.latitude"], inputs["site.longitude"]
    tilt, azimuth, albedo = inputs["array.tilt"], inputs["array.azimuth"], inputs["array.albedo"]
    rows = []
    plane = hourly.Plane(latitude, tilt, azimuth, albedo)
    for index, month in enumerate(inputs["solar.monthly"]):
        month = dict(month, _doy=KLEIN_DAYS[index])
        ours = hourly.daily_irradiation(month, plane)
        iso = _mean_day_pvlib(month, latitude, longitude, tilt, azimuth, albedo, "isotropic")
        hay = _mean_day_pvlib(month, latitude, longitude, tilt, azimuth, albedo, "haydavies")
        declination = float(solarposition.declination_spencer71(KLEIN_DAYS[index]) * 180 / np.pi)
        rows.append((index + 1, ours, iso, 100 * (ours - iso) / iso, hay, month["delta"], declination))
    worst = max(abs(r[3]) for r in rows)
    return rows, worst <= tolerance_pct, worst


def cell_temperature_check():
    """Cell temperature of the harness against pvlib's SAPM for the same coefficients."""
    sets = thermal.load()["sapm"]
    worst = 0.0
    for coeffs in (thermal.coefficients(name) for name in sets):
        for g, ta, wind in ((1000, 25, 1), (800, 30, 3), (400, 10, 5)):
            ours = thermal.sapm_cell_c(coeffs, g, ta, wind)
            theirs = temperature.sapm_cell(g, ta, wind, coeffs.a, coeffs.b, coeffs.dt_c)
            worst = max(worst, abs(ours - theirs))
    return worst


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project")
    parser.add_argument("--tolerance-pct", type=float, default=3.0)
    arguments = parser.parse_args(argv)
    project = Project.load(arguments.project)
    outputs = json.loads((project.build_path / "solar-resource" / "outputs.json").read_text(encoding="utf-8"))
    values = {o["name"]: o["value"] for o in outputs["outputs"]}
    rows, passed, worst = compare(values, arguments.tolerance_pct)
    print("month  harness  pvlib-iso  diff%  pvlib-hay-davies   delta(harness)  delta(pvlib)   [kWh/m2.day on the plane]")
    for m, ours, iso, diff, hay, d1, d2 in rows:
        print(f"{m:5d}  {ours:7.3f}  {iso:9.3f}  {diff:+5.2f}  {hay:16.3f}   {d1:13.2f}  {d2:12.2f}")
    print(f"worst difference against the same isotropic model: {worst:.2f} % (tolerance {arguments.tolerance_pct} %)")
    print(f"cell temperature, worst difference: {cell_temperature_check():.6f} C")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
