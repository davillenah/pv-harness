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
    support_count: object = None  # panels of the support the 3D model closed, when it is published
    support_tilt: object = None


def build(requirements):
    data = dict(requirements["structure.geometry"])
    spacing = data.pop("spacing", None)
    geometry = Geometry(allowance=Allowance(**data.pop("allowance")), spacing=Spacing(**spacing) if spacing else None,
                        **data)
    module = PvModule(requirements["pv_module.length"], requirements["pv_module.width"],
                      requirements["pv_module.power"])
    return Context(requirements["array.tilt"], requirements["array.azimuth"], requirements["site.latitude"],
                   requirements["site.longitude"], geometry, module, requirements["pv_module.model"],
                   requirements.get("support.panel_count"), requirements.get("support.panel_tilt"))
