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


def _numbers(materials, text):
    """Item numbers link the lists with the quotation sheet: unique, and with a header for their column."""
    numbers = [str(m["item"]) for m in materials if m.get("item")]
    repeated = sorted({n for n in numbers if numbers.count(n) > 1})
    if repeated:
        raise ParameterError(f"materials: repeated item {', '.join(repeated)}")
    if numbers and not text.get("item_header"):
        raise ParameterError("output_text.item_header: give the header of the item column")


def parse(raw):
    reader = ParameterReader(raw, "equipment-lists")
    materials, text = _items(reader, "materials", MATERIAL_KEYS), reader.raw("output_text")
    _numbers(materials, text)
    return Parameters(materials, _items(reader, "extra_cables", CABLE_KEYS), text)
