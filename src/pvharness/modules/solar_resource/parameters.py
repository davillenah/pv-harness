"""Design parameters of the solar resource study. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.modules.solar_resource.pvgis import Settings

MONTHS = 12


@dataclass(frozen=True)
class Plane:
    tilt: float
    azimuth: float
    albedo: float


@dataclass(frozen=True)
class Method:
    mean_day_numbers: tuple
    days_per_month: tuple
    integration_points: int
    min_cos_zenith: float
    optimum_search: dict
    tilt_sweep: tuple
    azimuth_sweep: tuple
    albedo_sweep: tuple
    plateau_tolerance_pct: float
    sweep_points: int
    grid_points: int


@dataclass(frozen=True)
class Parameters:
    latitude: float
    longitude: float
    standard_meridian: float
    plane: Plane
    structure_bearing: float
    solar_constant_kw: float
    ghi: tuple
    ghi_nasa: tuple
    ghi_annex: tuple
    poa_pvgis: tuple
    ambient_c: tuple
    pvgis: object
    method: Method
    project: dict
    location: dict
    array: dict
    meteo: dict
    reference: dict
    text: dict
    precipitation_mm: tuple = ()  # monthly mean precipitation; empty: the climate classification stays open
    wind_m_s: tuple = ()  # monthly mean wind speed at the site; empty: it stays open in the yield memo

    @property
    def tilt_key(self):
        return int(round(self.plane.tilt))

    @property
    def azimuth_key(self):
        return int(round(self.plane.azimuth))

    @property
    def tilt_sweep(self):
        return tuple(sorted(set(self.method.tilt_sweep) | {self.tilt_key}))

    @property
    def azimuth_sweep(self):
        return tuple(sorted(set(self.method.azimuth_sweep) | {self.azimuth_key, self.equator_azimuth}))

    @property
    def equator_azimuth(self):
        """Azimuth of a plane facing the equator: north in the southern hemisphere, south in the northern one."""
        return 0 if self.latitude < 0 else 180

    @property
    def albedo_sweep(self):
        return tuple(sorted({float(v) for v in self.method.albedo_sweep} | {self.plane.albedo}))


def _method(reader):
    sweep = reader.series("azimuth_sweep")
    search = reader.section("optimum_search")
    days = reader.series("days_per_month", MONTHS)
    if round(sum(days)) != 365:
        raise ParameterError("method.days_per_month: the days of the twelve months must add up to 365")
    for key in ("tilt_min", "tilt_max", "azimuth_min", "azimuth_max"):
        search.number(key, 0, 360)
    return Method(reader.series("mean_day_numbers", MONTHS), reader.series("days_per_month", MONTHS),
                  reader.integer("integration_points", 25), float(reader.number("min_cos_zenith", 0.001, 0.5)),
                  dict(search.data), reader.series("tilt_sweep"), sweep, reader.series("albedo_sweep"),
                  reader.number("plateau_tolerance_pct", 0), reader.integer("sweep_points", 25, default=241),
                  reader.integer("grid_points", 25, default=121))


def parse(raw):
    root = ParameterReader(raw, "solar-resource")
    location, array, meteo = root.section("location"), root.section("array"), root.section("meteo")
    plane = Plane(float(array.number("tilt", 0, 90)), float(array.number("azimuth", -180, 360)) % 360,
                  float(array.number("albedo", 0, 1)))

    def monthly(key):
        return tuple(float(v) for v in meteo.series(key, MONTHS))

    pvgis = meteo.section("pvgis")
    rain = () if meteo.raw("precipitation_mm", None) is None else monthly("precipitation_mm")
    if rain and (min(rain) < 0 or not meteo.text("precipitation_source", "").strip()):
        raise ParameterError("solar-resource.meteo.precipitation_mm: give twelve values of zero or more, with their "
                             "precipitation_source")
    wind = () if meteo.raw("wind_speed_m_s", None) is None else monthly("wind_speed_m_s")
    if wind and (min(wind) < 0 or max(wind) > 60 or not meteo.text("wind_source", "").strip()):
        raise ParameterError("solar-resource.meteo.wind_speed_m_s: give twelve values from 0 to 60 m/s, with their "
                             "wind_source")
    return Parameters(
        latitude=float(location.number("latitude", -66, 66)),
        longitude=float(location.number("longitude", -180, 180)),
        standard_meridian=float(location.number("standard_meridian", -180, 180)),
        plane=plane,
        structure_bearing=float(array.number("structure_bearing", 0, 360)),
        solar_constant_kw=float(root.number("solar_constant_kw", 1.3, 1.4)),
        ghi=(), ghi_nasa=monthly("ghi_nasa"), ghi_annex=monthly("ghi_annex"), poa_pvgis=(),
        ambient_c=monthly("ambient_temperature_c"),
        pvgis=Settings(pvgis.text("endpoint"), pvgis.text("database")),
        method=_method(root.section("method")),
        project=root.section("project").data, location=location.data, array=array.data, meteo=meteo.data,
        reference=root.section("reference_case").data, text=root.section("output_text").data, precipitation_mm=rain, wind_m_s=wind)
