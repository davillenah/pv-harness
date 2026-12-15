"""Quantities of equipment and cables. Pure functions."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError

CALCULATED, ESTIMATED, PENDING = "calculated", "estimated", "pending"


@dataclass(frozen=True)
class Material:
    category: str
    description: str
    specification: str
    quantity: object
    unit: str
    state: str
    item: str = ""  # number of the item in the bill of materials and the quotation sheet ("1.01"); may be blank


@dataclass(frozen=True)
class Cable:
    code: str
    service: str
    origin: str
    destination: str
    cable: str
    section: str
    length_m: object
    state: str


@dataclass(frozen=True)
class Study:
    materials: tuple
    cables: tuple
    dc_total_m: float
    ac_total_m: float

    @property
    def pending(self):
        return sum(item.state == PENDING for item in self.materials + self.cables)


def resolve(quantity, facts):
    """A name takes the value from the design. A number, or a multiple of a design value (``{"of", "times"}``),
    is an estimate. Nothing stays to be defined."""
    if quantity is None:
        return None, PENDING
    if isinstance(quantity, str):
        return _fact(quantity, facts), CALCULATED
    if isinstance(quantity, dict):
        return _fact(quantity["of"], facts) * quantity["times"], ESTIMATED
    return quantity, ESTIMATED


def _fact(name, facts):
    if name not in facts:
        raise ParameterError(f"unknown design quantity {name!r}: use one of {', '.join(sorted(facts))}")
    return facts[name]


def materials(items, facts):
    rows = []
    for item in items:
        quantity, state = resolve(item["quantity"], facts)
        rows.append(Material(item["category"], item["description"].format(**facts),
                             item["specification"].format(**facts), quantity, item["unit"], state, item.get("item", "")))
    return tuple(rows)


def _cable(code, wording, values, length, state):
    texts = [wording[key].format(**values) for key in ("service", "origin", "destination", "cable", "section")]
    return Cable(code, *texts, length, state)


def string_cables(strings, wording, facts):
    """One run per string; the length is per polarity, half of the circuit."""
    rows = []
    for item in strings:
        values = dict(facts, **item, first=item["modules"][0], last=item["modules"][-1])
        if item.get("section_mm2"):  # each string may have its own section (CHG-252)
            values["dc_section"] = item["section_mm2"]
        rows.append(_cable(f"DC-{item['string']}", wording, values, item["circuit_length_m"] / 2, CALCULATED))
    return tuple(rows)


def feeder_cables(count, length_m, wording, facts):
    return tuple(_cable(f"AC-{n:02d}", wording, dict(facts, inverter=n), length_m, ESTIMATED)
                 for n in range(1, count + 1))


def extra_cables(items, facts):
    return tuple(_cable(item["code"], item, facts, item["length_m"],
                        PENDING if item["length_m"] is None else ESTIMATED) for item in items)


def run(parameters, design):
    facts, wording = design.facts, parameters.text["cables"]
    dc = string_cables(design.strings, wording["dc"], facts)
    ac = feeder_cables(facts["inverters"], design.feeder_length_m, wording["ac"], facts)
    cables = dc + ac + extra_cables(parameters.extra_cables, facts)
    return Study(materials(parameters.materials, facts), cables, sum(2 * c.length_m for c in dc),
                 sum(c.length_m for c in ac))
