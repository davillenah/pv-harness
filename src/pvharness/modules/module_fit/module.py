"""Plugin facade of the module fit."""
from dataclasses import dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.shared import basis, catalogue
from pvharness.modules.module_fit import domain, figures, parameters, presenter, record


@dataclass(frozen=True)
class Results:
    tilt_deg: float
    geometry: object
    fits: dict  # identifier -> orientation name -> layout


class ModuleFitModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        tilt = float(requirements["array.tilt"])
        if not 0 <= tilt < 90:
            raise ParameterError(f"module-fit: the tilt {tilt:g} must be at least 0 and below 90 degrees")
        geometry = basis.geometry_from(requirements["structure.geometry"])
        domain.require_row_spacing(geometry, requirements.get("installation.mounting"))
        return Results(tilt, geometry, domain.fit_all(p.candidates, geometry, tilt))

    def outputs(self, p, results):
        return [Output("catalogue.modules", catalogue.to_data(p.candidates), "-", "declared"),
                Output("fit.modules", domain.to_data(results.fits), "-")]

    def markers(self, p, results):
        return presenter.Presenter(p, results).markers()

    def serialize(self, p, results):
        return record.build(results)

    def figures(self, p, results, directory):
        return figures.draw(p, results, directory)
