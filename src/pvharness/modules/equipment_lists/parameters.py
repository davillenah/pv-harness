"""Validated wording and choices of the lists. Quantities come from the design."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

MATERIAL_KEYS = ("category", "description", "specification", "quantity", "unit")
CABLE_KEYS = ("code", "service", "origin", "destination", "cable", "section", "length_m")


@dataclass(frozen=True)
class Parameters:
    materials: tuple
    extra_cables: tuple
    text: dict


def _items(reader, key, required):
    items = reader.raw(key)
    for index, item in enumerate(items):
        missing = [name for name in required if name not in item]
        if missing:
            raise ParameterError(f"{key}[{index}]: missing {', '.join(missing)}")
    return tuple(items)


def parse(raw):
    reader = ParameterReader(raw, "equipment-lists")
    return Parameters(_items(reader, "materials", MATERIAL_KEYS), _items(reader, "extra_cables", CABLE_KEYS),
                      reader.raw("output_text"))
