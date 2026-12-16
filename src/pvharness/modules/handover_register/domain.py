"""Rows of the register and of the serial number sheets. Pure functions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Equipment:
    kind: str  # "modules" or "inverters"
    brand: str
    model: str
    quantity: int
    certificates: tuple
    product_warranty_years: object
    performance_warranty_years: object  # modules only


@dataclass(frozen=True)
class Register:
    equipment: tuple
    modules: tuple  # (string, inverter, module id) in the order of the strings
    inverters: tuple  # inverter numbers

    @property
    def open_warranties(self):
        return [e.kind for e in self.equipment if e.product_warranty_years is None]


def run(p, sheet, inverter, units, strings):
    modules = tuple((s["string"], s["inverter"], m) for s in strings for m in s["modules"])
    equipment = (
        Equipment("modules", sheet.get("brand", ""), sheet.get("model", ""), len(modules), p.module_certificates,
                  sheet.get("product_warranty_years"), sheet.get("performance_warranty_years")),
        Equipment("inverters", inverter.get("brand", ""), inverter.get("model", ""), int(units),
                  p.inverter_certificates, p.inverter_warranty_years, None))
    return Register(equipment, modules, tuple(range(1, int(units) + 1)))
