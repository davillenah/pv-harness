"""Data received from earlier modules."""
from dataclasses import dataclass

from pvharness.modules.array_layout.parameters import PvModule
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry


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


def build(requirements):
    data = dict(requirements["structure.geometry"])
    geometry = Geometry(allowance=Allowance(**data.pop("allowance")), **data)
    module = PvModule(requirements["pv_module.length"], requirements["pv_module.width"],
                      requirements["pv_module.power"])
    return Context(requirements["array.tilt"], requirements["array.azimuth"], requirements["site.latitude"],
                   requirements["site.longitude"], geometry, module, requirements["pv_module.model"],
                   requirements["array.configuration"])
