"""Data received from earlier modules."""
from dataclasses import dataclass

from pvharness.modules.array_layout.parameters import PvModule
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry
from pvharness.shared.row_spacing import Spacing


@dataclass(frozen=True)
class Context:
    tilt: float
    azimuth: float
    latitude: float
    longitude: float
    geometry: Geometry
    module: PvModule
    model: str
    configuration: str
    months: tuple = ()  # monthly irradiation of the site, for the shade between rows
    albedo: float = 0.0


def build(requirements):
    data = dict(requirements["structure.geometry"])
    spacing = data.pop("spacing", None)
    geometry = Geometry(allowance=Allowance(**data.pop("allowance")), spacing=Spacing(**spacing) if spacing else None,
                        **data)
    module = PvModule(requirements["pv_module.length"], requirements["pv_module.width"],
                      requirements["pv_module.power"])
    return Context(requirements["array.tilt"], requirements["array.azimuth"], requirements["site.latitude"],
                   requirements["site.longitude"], geometry, module, requirements["pv_module.model"],
                   requirements["array.configuration"], tuple(requirements.get("solar.monthly", ())),
                   requirements.get("array.albedo", 0.0))
