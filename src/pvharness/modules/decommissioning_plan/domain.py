"""Mass of each stream removed at decommissioning and the part recovered. Pure functions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    kind: str
    quantity: str  # "204 u", "350 m"
    mass_kg: object  # None while a mass is not known
    destination: str
    recovery_pct: float
    source: str

    @property
    def recovered_kg(self):
        return None if self.mass_kg is None else self.mass_kg * self.recovery_pct / 100


@dataclass(frozen=True)
class Plan:
    lines: tuple
    unknown_sections: tuple  # cable sections without a declared mass per metre

    @property
    def mass_kg(self):
        return sum(l.mass_kg for l in self.lines if l.mass_kg is not None)

    @property
    def recovered_kg(self):
        return sum(l.recovered_kg for l in self.lines if l.recovered_kg is not None)

    @property
    def complete(self):
        return all(l.mass_kg is not None for l in self.lines)


def _weight(value, count):
    return None if value is None else float(value) * count


def run(p, module_count, sheet, inverter, units, cables):
    streams = {s.kind: s for s in p.streams}
    length = sum(float(c.get("length_m") or 0) for c in cables)
    unknown = tuple(sorted({c.get("section", "") for c in cables} - set(p.cable_kg_per_m)))
    cable_mass = None if unknown else sum(float(c.get("length_m") or 0) * p.cable_kg_per_m[c["section"]] for c in cables)
    masses = {"modules": (f"{module_count} u", _weight(sheet.get("weight_kg"), module_count)),
              "inverters": (f"{units} u", _weight(inverter.get("weight_kg"), units)),
              "cables": (f"{length:.0f} m", cable_mass)}
    lines = tuple(Line(kind, masses[kind][0], masses[kind][1], streams[kind].destination, streams[kind].recovery_pct,
                       streams[kind].source) for kind in ("modules", "inverters", "cables"))
    return Plan(lines, unknown)
