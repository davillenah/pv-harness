"""Second opinion on the annual calculations of an example: the harness against pvlib, hour by hour.

The harness works with the mean day of each month. pvlib is given the same monthly irradiation, turned into a year of
15 minute steps, and the two are compared module by module: irradiation on the plane (MC-01), shade between rows
(MC-05-F), incidence angle (MC-05-S), cell temperature and annual energy (MC-09). pvlib is a reference
implementation, not the truth, and the radiation of the examples is invented: the numbers compare methods, not a site.

    python tools/validate_pvlib.py [example ...] [--json file]

The hourly year needs an assumption the monthly data cannot give: how the clearness varies from day to day. The days
of a month are spread with a fixed standard deviation (``SPREAD``) around its mean; it is stated here and in
``docs/validation.md``. A tool for the maintainers, never part of the harness. ``h5py`` is only needed by pvlib for a
turbidity table this check does not use: when it is missing an empty stand-in module is registered.
"""
import argparse
import json
import shutil
import sys
import tempfile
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
import pvlib  # noqa: E402
from pvlib import iam, inverter, irradiance, shading, solarposition, temperature, tracking  # noqa: E402
from scipy.stats import norm  # noqa: E402

from pvharness.core.pipeline import Pipeline  # noqa: E402
from pvharness.core.project import Project  # noqa: E402
from pvharness.core.registry import Registry  # noqa: E402

EXAMPLES = ROOT / "examples"
DEFAULT = ("residential-pitched-roof", "commercial-flat-roof", "ground-mounted")
DAYS = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
MIN_COS = 0.05
SPREAD = 0.28  # standard deviation of the daily clearness around its monthly mean, relative to it
GAMMA, NOCT, EFFICIENCY, WIND = -0.003, 43, 0.2089, 1.0
MODELS = ("isotropic", "haydavies", "perez")


class Synthetic:
    """The invented radiation series of the examples, answering in place of the external service."""

    def __init__(self):
        self.data = json.loads((EXAMPLES / "synthetic-radiation.json").read_text(encoding="utf-8"))

    def get_json(self, url):
        return self.data["horizontal" if "angle=0&" in url else "plane"]


def harness_values(example):
    """Every published value of the complete pipeline run on a copy of the example."""
    source = EXAMPLES / example
    own = not source.is_dir()  # not an example: a project folder, whose radiation is asked of the real service
    if own:
        source = Path(example)
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / source.name
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("build", "cache", "simulations"))
        pipeline = Pipeline(Project.load(target), Registry.discover(), draw_figures=False,
                            transport=None if own else Synthetic())
        return {key: value for report in pipeline.run() for key, value in report.envelope.values().items()}


def geometry(values):
    """Site, planes and rows of the example, read from what its own study published."""
    first = values["layout.placements"][0]
    tilt, azimuth = values["array.tilt"], values["array.azimuth"]
    areas = values.get("layout.areas") or [dict(modules=values["layout.module_count"], kwp=values["layout.dc_power"])]
    planes = [(a.get("tilt_deg", tilt), a.get("azimuth_deg", azimuth), a["kwp"] * 1000) for a in areas]
    return dict(latitude=values["site.latitude"], longitude=values["site.longitude"], albedo=values["array.albedo"],
                planes=planes, rows=values["layout.rows"], pitch=values["layout.row_pitch"],
                slope=first["size_across_m"] / np.cos(np.radians(tilt)))


def monthly_mean(series, mid):
    """Daily mean in kWh/m2.day of each month of a W/m2 series every 15 minutes."""
    return np.array([series[mid.month == m + 1].sum() * 0.25 / DAYS[m] / 1000 for m in range(12)])


def pct(a, b):
    return (np.asarray(a) - np.asarray(b)) / np.asarray(b) * 100


def clearness_factors(days, mean_factor):
    """Day factors spread around the mean with fixed quantiles of a normal law, truncated, and mean kept."""
    quantiles = norm.ppf((np.arange(days) + 0.5) / days)
    factor = np.clip(mean_factor + SPREAD * mean_factor * quantiles, 0.12, 0.98)
    return factor * (mean_factor * days / factor.sum())


def sky(months, site):
    """A year whose monthly mean daily GHI is that of the harness: a clear-sky shape scaled day by day."""
    offset = round(site["longitude"] / 15)
    index = pd.date_range(pd.Timestamp("2021-01-01", tz=f"Etc/GMT{-offset:+d}"), periods=365 * 96, freq="15min")
    mid = index + pd.Timedelta(minutes=7.5)
    pos = solarposition.get_solarposition(mid, site["latitude"], site["longitude"])
    clear = pvlib.clearsky.haurwitz(pos["apparent_zenith"])["ghi"].clip(lower=0)
    ghi, day_of_year = clear.copy(), np.asarray(mid.day_of_year)
    for m in range(12):
        days = np.unique(day_of_year[mid.month == m + 1])
        daily = np.array([clear[day_of_year == d].sum() * 0.25 for d in days])
        factors = clearness_factors(len(days), months[m]["H"] * 1000 * len(days) / daily.sum())
        order = np.random.default_rng(m).permutation(len(days))  # fixed seed: no order of clearness within a month
        for d, k in zip(days, factors[order]):
            ghi[day_of_year == d] = clear[day_of_year == d] * k
    return mid, pos, ghi, day_of_year, irradiance.get_extra_radiation(mid, solar_constant=1367)


def split(ghi, pos, day_of_year, months, mid):
    """Beam and diffuse two ways: Erbs by pvlib, and the monthly diffuse fraction of the harness for every hour."""
    out = irradiance.erbs(ghi, pos["zenith"], day_of_year)
    erbs = [pd.Series(np.asarray(out[k]), index=ghi.index).fillna(0) for k in ("dni", "dhi")]
    fraction = pd.Series([months[m - 1]["Hd"] / months[m - 1]["H"] for m in mid.month], index=ghi.index)
    cosz = np.cos(np.radians(pos["zenith"]))
    diffuse = ghi * fraction
    beam = ((ghi - diffuse) / cosz.clip(lower=MIN_COS)).where(cosz > MIN_COS, 0)
    return tuple(erbs), (beam, diffuse)


def poa(model, plane, pos, parts, ghi, extra, albedo):
    dni, dhi = parts
    airmass = pvlib.atmosphere.get_relative_airmass(pos["apparent_zenith"])
    return irradiance.get_total_irradiance(plane[0], plane[1], pos["apparent_zenith"], pos["azimuth"], dni, ghi, dhi,
                                           dni_extra=extra, airmass=airmass, albedo=albedo, model=model).fillna(0)


def row_share(plane, pos, site):
    """Fraction of the beam on the plane that the row in front takes away, front row never shaded."""
    if site["rows"] < 2:
        return 0.0
    for rotation in (plane[0], -plane[0]):
        found = tracking.calc_surface_orientation(rotation, 0, 90)
        tilt, azimuth = float(np.ravel(found["surface_tilt"])[0]), float(np.ravel(found["surface_azimuth"])[0])
        if abs(tilt - plane[0]) < 1e-6 and abs((azimuth - plane[1] + 180) % 360 - 180) < 1e-6:
            break
    fraction = shading.shaded_fraction1d(pos["apparent_zenith"], pos["azimuth"], 90, rotation,
                                         collector_width=site["slope"], pitch=site["pitch"]).fillna(0)
    return fraction * (site["rows"] - 1) / site["rows"]


def chain(parts, plane, pos, mid, months, shade, scale=None):
    """Effective irradiance, cell temperature and losses of one plane. ``scale``: monthly factor on the irradiance."""
    ambient = pd.Series([months[m - 1]["ta"] + 3.0 for m in mid.month], index=mid)  # daytime rise as the harness
    beam, diffuse = parts["poa_direct"], parts["poa_diffuse"] + parts["poa_ground_diffuse"]
    if scale is not None:
        factor = pd.Series([scale[m - 1] for m in mid.month], index=mid)
        beam, diffuse = beam * factor, diffuse * factor
    shaded = beam - beam * shade
    factor = iam.ashrae(irradiance.aoi(plane[0], plane[1], pos["apparent_zenith"], pos["azimuth"]), b=0.05)
    factor = factor.fillna(0).clip(0, 1)
    effective, total = shaded * factor + diffuse, shaded + diffuse
    cell = temperature.noct_sam(total, ambient, WIND, noct=NOCT, module_efficiency=EFFICIENCY)
    lost = (effective * GAMMA * (cell - 25).clip(lower=0)).sum() / -effective.sum() * 100
    return dict(effective=effective, cell=cell, incidence=float((shaded * (1 - factor)).sum() / (beam + diffuse).sum() * 100),
                rows=float((beam * shade).sum() / (beam + diffuse).sum() * 100), thermal=float(lost))


def annual_energy(planes, values):
    """Annual AC energy with the fixed losses the harness declares and the inverter model of pvlib (pvwatts)."""
    fixed = dict(values["production.losses"]["fixed"])
    keep = (1 - fixed["soiling"] / 100) * (1 - fixed["mismatch"] / 100) * (1 - fixed["dc"] / 100)
    pdc0 = values["inverter.ac_power"] * 1000 / 0.97
    dc = sum(c["effective"] / 1000 * wp * (1 + GAMMA * (c["cell"] - 25)) for c, wp in planes) * keep
    ac = inverter.pvwatts(dc, pdc0, 0.97).fillna(0)
    zeta = (dc / pdc0).clip(lower=1e-6)
    unlimited = (0.97 / 0.9637 * (-0.0162 * zeta - 0.0059 / zeta + 0.9858) * dc).where(dc > 0, 0).clip(lower=0)
    tail = (1 - fixed["ac"] / 100) * (1 - fixed["other"] / 100)
    return dict(kwh=float(ac.sum() * 0.25 / 1000 * tail), inverter_pct=float((1 - ac.sum() / dc.sum()) * 100),
                clipping_pct=float((unlimited - ac).clip(lower=0).sum() / dc.sum() * 100))


def transposition(months, site, mid, pos, ghi, extra, splits):
    """Irradiation on the first plane: the harness, and pvlib with three transposition models."""
    erbs, own = splits
    plane = site["planes"][0]
    found = {"harness": np.array([m["HT"] for m in months])}
    for model in MODELS:
        found[f"{model}, Erbs"] = monthly_mean(poa(model, plane, pos, erbs, ghi, extra, site["albedo"])["poa_global"], mid)
    found["isotropic, harness diffuse"] = monthly_mean(
        poa("isotropic", plane, pos, own, ghi, extra, site["albedo"])["poa_global"], mid)
    return found


def validate(example):
    """Every comparison of one example, as plain numbers."""
    values = harness_values(example)
    if "production.losses" not in values:
        return dict(example=Path(example).parent.parent.name if Path(example).is_dir() else example,
                    skipped="the project has no production study to compare")
    months, site = values["solar.monthly"], geometry(values)
    mid, pos, ghi, day_of_year, extra = sky(months, site)
    erbs, own = split(ghi, pos, day_of_year, months, mid)
    shade = row_share(site["planes"][0], pos, site) if "rows.loss" in values else 0.0  # no rows studied: no shade
    ratio = np.array(values.get("planes.monthly_ratio") or [1.0] * 12)
    target = np.array([m["HT"] for m in months]) * ratio
    weights = [wp for *_, wp in site["planes"]]
    blend = sum(monthly_mean(poa("isotropic", p, pos, own, ghi, extra, site["albedo"])["poa_global"], mid) * w
                for p, w in zip(site["planes"], weights)) / sum(weights)
    runs = {}
    for label, parts_of, scale in (("pvlib, Perez and Erbs", lambda p: poa("perez", p, pos, erbs, ghi, extra, site["albedo"]), None),
                                   ("pvlib, on the irradiation of the harness", lambda p: poa("isotropic", p, pos, own, ghi, extra, site["albedo"]), target / blend)):
        planes = [(chain(parts_of(p), p, pos, mid, months, shade if p == site["planes"][0] else 0.0, scale), p[2])
                  for p in site["planes"]]
        runs[label] = dict(first=planes[0][0], energy=annual_energy(planes, values))
    found = transposition(months, site, mid, pos, ghi, extra, (erbs, own))
    return dict(example=Path(example).parent.parent.name if Path(example).is_dir() else example, irradiation=found, runs=runs, harness=dict(
        energy=values["production.annual"], incidence=values["shading.incidence_loss"], rows=values.get("rows.loss") or 0.0,
        thermal=values["production.losses"]["thermal_pct"], clipping=values["inverter.clipping"]["nominal_pct"],
        boosted_clipping=values["inverter.clipping"]["boosted_pct"]))


def annual(series):
    return float((np.asarray(series) * DAYS).sum() / 365)


def lines(result):
    """The comparison of one example as Markdown lines."""
    if "skipped" in result:
        return [f"### {result['example']}", "", f"Not compared: {result['skipped']}.", ""]
    harness, found = result["harness"], result["irradiation"]
    out = [f"### {result['example']}", "", "| Irradiation on the plane | kWh/m2.day | harness against it | worst month |", "|---|---|---|---|"]
    for label, series in found.items():
        if label != "harness":
            worst = pct(found["harness"], series)
            out.append(f"| {label} | {annual(series):.3f} | {pct(annual(found['harness']), annual(series)):+.2f} % "
                       f"| {worst[np.abs(worst).argmax()]:+.1f} % |")
    out += ["", "| Item | harness | pvlib, on the irradiation of the harness | pvlib, Perez and Erbs |", "|---|---|---|---|"]
    same, perez = (result["runs"][k] for k in ("pvlib, on the irradiation of the harness", "pvlib, Perez and Erbs"))
    for name, key in (("shade between rows, %", "rows"), ("incidence angle, %", "incidence"), ("cell temperature, %", "thermal")):
        out.append(f"| {name} | {harness[key]:.3f} | {same['first'][key]:.3f} | {perez['first'][key]:.3f} |")
    out.append(f"| annual energy, kWh | {harness['energy']:.0f} | {same['energy']['kwh']:.0f} "
               f"({pct(harness['energy'], same['energy']['kwh']):+.2f} %) | {perez['energy']['kwh']:.0f} "
               f"({pct(harness['energy'], perez['energy']['kwh']):+.2f} %) |")
    out.append(f"| clipping, % of the DC energy | {harness['clipping']:.2f} (with cloud boost {harness['boosted_clipping']:.2f}) "
               f"| {same['energy']['clipping_pct']:.2f} | {perez['energy']['clipping_pct']:.2f} |")
    return out + [""]


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("examples", nargs="*", default=list(DEFAULT))
    parser.add_argument("--json", help="write the numbers to this file")
    given = parser.parse_args(arguments)
    results = [validate(name) for name in given.examples]
    print("\n".join(line for result in results for line in lines(result)))
    if given.json:
        Path(given.json).write_text(json.dumps(results, indent=1, default=lambda x: x.tolist()), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
