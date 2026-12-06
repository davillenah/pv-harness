"""Plugin facade of the module selection."""
from dataclasses import asdict, dataclass, replace

from pvharness.contracts.envelope import Output
from pvharness.core.errors import ParameterError
from pvharness.core.module import Module
from pvharness.shared import thermal
from pvharness.modules.module_selection import domain, figures, parameters, presenter, record


@dataclass(frozen=True)
class Results:
    tilt_deg: float
    selection: domain.Selection
    geometry: object = None  # the geometry used, with the site data row spacing needs


SPACED_MOUNTINGS = ("flat-roof", "ground")  # tilted rows on a horizontal surface


def _with_thermal(p, mounting):
    """The heat-loss set of the mounting, when the model needs one and the project did not name it."""
    k = p.conditions
    if k.thermal_model != "sapm" or k.thermal is not None:
        return p
    name = thermal.default_set(mounting)
    if name is None:
        raise ParameterError(f"module-selection.conditions.thermal_set: mounting {mounting!r} has no default set")
    return replace(p, conditions=replace(k, thermal_set=name, thermal=thermal.coefficients(name)))


def _placed(p, requirements):
    """Parameters with the site data completed, refusing tilted rows without a spacing rule."""
    mounting, spacing = requirements.get("installation.mounting"), p.geometry.spacing
    p = _with_thermal(p, mounting)
    if not spacing:
        if mounting in SPACED_MOUNTINGS:
            raise ParameterError(f"module-selection.geometry.row_spacing: required for {mounting}")
        return p
    spacing = replace(spacing, latitude=requirements.get("site.latitude"), azimuth=requirements.get("array.azimuth"))
    return replace(p, geometry=replace(p.geometry, spacing=spacing))


def _geometry(geometry):
    data = asdict(geometry)
    if geometry.spacing is None:
        del data["spacing"]
    return data


def _candidate(p, key):
    return next(c for c in p.candidates if c.id == key)


DATASHEET_FIELDS = ("id", "brand", "model", "technology", "cells", "pmax_w", "length_m", "width_m", "thickness_m",
                    "weight_kg", "efficiency_pct", "voc_v", "vmp_v", "isc_a", "imp_a", "g_pmax_pct", "g_voc_pct",
                    "g_isc_pct", "nmot_c", "series_fuse_a", "max_voltage_v", "iec61730_class", "bypass_diodes",
                    "degradation_first_year_pct", "degradation_annual_pct", "product_warranty_years",
                    "performance_warranty_years")


def _datasheet(candidate):
    """Catalogue data of the selected module, for the electrical memos."""
    return {name: getattr(candidate, name) for name in DATASHEET_FIELDS}


class ModuleSelectionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        tilt = float(requirements["array.tilt"])
        if not 0 <= tilt < 90:
            raise ParameterError(f"module-selection: the tilt {tilt:g} must be at least 0 and below 90 degrees")
        p = _placed(p, requirements)
        return Results(tilt, domain.select(p, tilt), p.geometry)

    def outputs(self, p, results):
        candidate = _candidate(p, results.selection.selected)
        result = results.selection.evaluations[candidate.id]
        chosen = result.layouts[result.best]
        return [Output("pv_module.id", candidate.id, "-"),
                Output("pv_module.model", f"{candidate.brand} {candidate.model}", "-", "declared"),
                Output("pv_module.weight", candidate.weight_kg, "kg", "declared"),
                Output("pv_module.voc_cold", result.electrical.voc_cold, "V"),
                Output("array.configuration", result.best, "-"),
                Output("array.module_count", chosen.count, "-"),
                Output("array.dc_power", chosen.kwp, "kWp"),
                Output("array.module_mass", chosen.count * candidate.weight_kg, "kg"),
                Output("array.overhang_per_side", chosen.overhang_m, "m"),
                Output("array.end_clearance", chosen.end_clearance_m, "m"),
                Output("pv_module.test_load", str(candidate.test_load_pa), "-", "declared"),
                Output("pv_module.mechanical", {"rear_test_load_pa": candidate.rear_test_load_pa,
                                              "front_test_load_pa": candidate.front_test_load_pa}, "Pa", "declared"),
                Output("pv_module.power", candidate.pmax_w, "Wp", "declared"),
                Output("pv_module.length", candidate.length_m, "m", "declared"),
                Output("pv_module.width", candidate.width_m, "m", "declared"),
                Output("pv_module.datasheet", _datasheet(candidate), "-", "declared"),
                Output("pv_module.electrical", asdict(result.electrical), "-"),
                Output("design.conditions", asdict(p.conditions), "-", "input"),
                Output("pv_module.checks", dict(candidate.checks), "-", "declared"),
                Output("structure.geometry", _geometry(results.geometry), "-", "input")]

    def markers(self, p, results):
        return presenter.Presenter(replace(p, geometry=results.geometry), results.tilt_deg, results.selection).markers()

    def serialize(self, p, results):
        return record.build(replace(p, geometry=results.geometry), results.tilt_deg, results.selection)

    def figures(self, p, results, directory):
        return figures.draw(replace(p, geometry=results.geometry), results.tilt_deg, results.selection, directory)

    def warnings(self, p, results):
        candidate = _candidate(p, results.selection.selected)
        text = presenter.words()["warnings"]
        messages = []
        if p.conditions.design_load_front_pa is None and p.conditions.design_load_rear_pa is None:
            messages.append(text["load"].format(id=candidate.id))
        pending = [name for name, state in candidate.checks.items() if state != "yes"]
        if pending:
            messages.append(text["pending"].format(id=candidate.id, names=", ".join(pending)))
        return messages
