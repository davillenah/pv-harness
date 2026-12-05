"""Adapter for the PVGIS "PVcalc" service of the Joint Research Centre.

Only coordinates, plane angles and the database name are sent.
"""
from dataclasses import dataclass

from pvharness.core.errors import DataSourceError

MONTHS = 12
DAILY_IRRADIATION = "H(i)_d"


@dataclass(frozen=True)
class Settings:
    endpoint: str
    database: str


@dataclass(frozen=True)
class Series:
    daily: tuple
    year_min: int
    year_max: int


def aspect_of(azimuth_from_north):
    """PVGIS measures the aspect from south, positive towards west, in [-180, 180)."""
    return (azimuth_from_north % 360) - 180


def fetch(source, settings, latitude, longitude, tilt, azimuth):
    """Twelve monthly mean daily irradiations on the given plane."""
    query = {"lat": latitude, "lon": longitude, "angle": tilt, "aspect": aspect_of(azimuth) if tilt else 0,
             "raddatabase": settings.database, "peakpower": 1, "loss": 14, "outputformat": "json"}
    data = source.get_json(settings.endpoint, query)
    try:
        months = data["outputs"]["monthly"]["fixed"]
        daily = tuple(float(m[DAILY_IRRADIATION]) for m in sorted(months, key=lambda m: m["month"]))
        meteo = data["inputs"]["meteo_data"]
        years = int(meteo["year_min"]), int(meteo["year_max"])
    except (KeyError, TypeError, ValueError) as error:
        raise DataSourceError(f"unexpected PVGIS answer: {error!r}") from error
    if len(daily) != MONTHS:
        raise DataSourceError(f"PVGIS returned {len(daily)} months")
    return Series(daily, *years)
