"""Plugin facade of the solar resource study."""
from dataclasses import replace

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.solar_resource import figures, parameters, pvgis, record, study
from pvharness.modules.solar_resource.presenter import Presenter, words

DAILY = "kWh/m2.day"
MONTHLY_KEYS = ("delta", "ws", "H", "Hd", "HT", "N", "days", "ta", "wind")


def _months(p, results):
    """Monthly rows of the record, with the number of days of each month."""
    data = record.build(p, results)
    wind = p.wind_m_s or (None,) * len(p.ambient_c)
    return [dict(row, days=days, ta=ta, wind=v) for row, days, ta, v in
            zip(data["monthly"], data["inputs"]["days_per_month"], p.ambient_c, wind)]


def _summary(p, results):
    """Annual figures quoted by the consolidated report."""
    data = record.build(p, results)
    annual, contrast = data["annual"], data["comparison"]
    return dict(ghi_daily=annual["ghi_daily"], poa_daily=annual["poa_daily"], poa_yearly=annual["poa_yearly"],
                gain_pct=annual["gain_pct"], poa_nasa=contrast["poa_nasa"], poa_annex=contrast["poa_annex"],
                database=p.meteo["source"], first_year=p.meteo["period_start"], last_year=p.meteo["period_end"],
                wind_source=p.meteo.get("wind_source", ""))


class SolarResourceModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def acquire(self, p, services):
        """Horizontal and in-plane series always come from PVGIS for the adopted plane."""
        def series(tilt, azimuth):
            return pvgis.fetch(services.source, p.pvgis, p.latitude, p.longitude, tilt, azimuth)

        horizontal, plane = series(0, 0), series(p.plane.tilt, p.plane.azimuth)
        meteo = dict(p.meteo, period_start=horizontal.year_min, period_end=horizontal.year_max)
        return replace(p, ghi=horizontal.daily, poa_pvgis=plane.daily, meteo=meteo)

    def compute(self, p, requirements):
        return study.run(p)

    def outputs(self, p, results):
        annual = results.annual
        return [Output("array.tilt", p.plane.tilt, "deg", "input"),
                Output("array.azimuth", p.plane.azimuth, "deg", "input"),
                Output("array.albedo", p.plane.albedo, "-", "input"),
                Output("site.latitude", p.latitude, "deg", "input"),
                Output("site.longitude", p.longitude, "deg", "input"),
                Output("solar.ghi_daily", annual.ghi_daily, DAILY),
                Output("solar.poa_daily", annual.poa_daily, DAILY),
                Output("solar.poa_annual", annual.poa_daily * 365, "kWh/m2.year"),
                Output("solar.monthly", [{k: row[k] for k in MONTHLY_KEYS}
                                        for row in _months(p, results)], "-"),
                Output("site.project", {k: v for k, v in p.project.items() if k != "site_image"}, "-", "input"),
                Output("site.mount_height", p.array["mount_height_m"], "m", "input"),
                Output("solar.summary", _summary(p, results), "-"),
                Output("solar.optimum_tilt", float(results.optimum.tilt), "deg")]

    def blockers(self, p, results):
        """Without the monthly precipitation the climate classification stays open."""
        return [] if results.climate is not None else [words()["climate"]["open"]]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return record.build(p, results)

    def figures(self, p, results, directory):
        return figures.draw(p, results, directory)
