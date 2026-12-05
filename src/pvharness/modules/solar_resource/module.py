"""Plugin facade of the solar resource study."""
from dataclasses import replace

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.solar_resource import figures, parameters, pvgis, record, study
from pvharness.modules.solar_resource.presenter import Presenter

DAILY = "kWh/m2.day"
MONTHLY_KEYS = ("delta", "ws", "H", "Hd", "HT", "N", "days", "ta")


def _months(p, results):
    """Monthly rows of the record, with the number of days of each month."""
    data = record.build(p, results)
    return [dict(row, days=days, ta=ta) for row, days, ta in zip(data["mensual"], data["entrada"]["dm"], p.ambient_c)]


def _summary(p, results):
    """Annual figures quoted by the consolidated report."""
    data = record.build(p, results)
    annual, contrast = data["anual"], data["contraste"]
    return dict(ghi_daily=annual["H_dia"], poa_daily=annual["HT_dia"], poa_yearly=annual["HT_anio"],
                gain_pct=annual["ganancia_pct"], poa_nasa=contrast["HT_NASA"], poa_annex=contrast["HT_ANEXO"],
                database=p.meteo["source"], first_year=p.meteo["period_start"], last_year=p.meteo["period_end"])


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
                Output("site.project", dict(p.project), "-", "input"),
                Output("site.mount_height", p.array["mount_height_m"], "m", "input"),
                Output("solar.summary", _summary(p, results), "-"),
                Output("solar.optimum_tilt", float(results.optimum.tilt), "deg")]

    def markers(self, p, results):
        return Presenter(p, results).markers()

    def serialize(self, p, results):
        return record.build(p, results)

    def figures(self, p, results, directory):
        return figures.draw(p, results, directory)
