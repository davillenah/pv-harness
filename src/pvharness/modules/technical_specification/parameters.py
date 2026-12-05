"""Contract terms and owner requirements. A missing value stays to be defined: it is never invented."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

TERMS = ("module_product_warranty_years", "module_power_warranty_years", "inverter_warranty_years",
         "works_warranty_years", "execution_days")
# wording that depends on the project; a list is rendered as bullets
CLAUSES = ("scope_exclusions", "standards", "structure_label", "inverters", "ac_circuits", "grid_interface", "surge",
           "mounting", "works", "tests", "documents")


@dataclass(frozen=True)
class Parameters:
    terms: dict
    owner_earth_ohm: object
    owner_earth_confirmed: bool
    short_circuit_confirmed: bool
    text: dict


def _optional_positive(raw, name):
    value = raw.get(name)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ParameterError(f"technical-specification.{name}: must be a positive number or null")
    return value


def parse(raw):
    reader = ParameterReader(raw, "technical-specification")
    terms, owner = reader.raw("terms"), reader.raw("owner_requirements")
    text = reader.raw("output_text")
    missing = [name for name in CLAUSES if not text.get("clauses", {}).get(name)]
    if missing:
        raise ParameterError(f"technical-specification.output_text.clauses: missing {', '.join(missing)}")
    return Parameters({name: _optional_positive(terms, name) for name in TERMS},
                      _optional_positive(owner, "max_earth_resistance_ohm"),
                      bool(owner.get("earth_requirement_confirmed")), bool(owner.get("short_circuit_confirmed")),
                      text)
