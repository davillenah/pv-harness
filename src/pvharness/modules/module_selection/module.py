"""Plugin facade of the module selection."""
from dataclasses import asdict, dataclass

from pvharness.contracts.envelope import Output
from pvharness.core.module import Module
from pvharness.modules.module_selection import domain, figures, parameters, record
from pvharness.modules.module_selection.presenter import Presenter


@dataclass(frozen=True)
class Results:
    tilt_deg: float
    selection: domain.Selection


def _candidate(p, key):
    return next(c for c in p.candidates if c.id == key)


DATASHEET_FIELDS = ("id", "brand", "model", "technology", "cells", "pmax_w", "length_m", "width_m", "thickness_m",
                    "weight_kg", "efficiency_pct", "voc_v", "vmp_v", "isc_a", "imp_a", "g_pmax_pct", "g_voc_pct",
                    "g_isc_pct", "nmot_c", "series_fuse_a", "max_voltage_v")


def _datasheet(candidate):
    """Catalogue data of the selected module, for the electrical memos."""
    return {name: getattr(candidate, name) for name in DATASHEET_FIELDS}


class ModuleSelectionModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        tilt = float(requirements["array.tilt"])
        return Results(tilt, domain.select(p, tilt))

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
                Output("structure.geometry", asdict(p.geometry), "-", "input")]

    def markers(self, p, results):
        return Presenter(p, results.tilt_deg, results.selection).markers()

    def serialize(self, p, results):
        return record.build(p, results.tilt_deg, results.selection)

    def figures(self, p, results, directory):
        return figures.draw(p, results.tilt_deg, results.selection, directory)

    def warnings(self, p, results):
        candidate = _candidate(p, results.selection.selected)
        messages = [f"{candidate.id}: wind suction capacity is not verified here; the wind study must verify it."]
        pending = [name for name, state in candidate.checks.items() if state != "yes"]
        if pending:
            messages.append(f"{candidate.id}: not verified against official documents: {', '.join(pending)}.")
        return messages
