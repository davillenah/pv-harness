"""Declared part of the data sheet: the test loads of the module and the wording that only the project knows."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

ROW_KEYS = {"closed": ("item", "value", "source"), "assumptions": ("item", "value", "origin")}


@dataclass(frozen=True)
class Parameters:
    test_load_front_pa: float
    test_load_rear_pa: float
    test_load_source: str
    closed: tuple
    assumptions: tuple
    questions: tuple
    remarks: tuple


def _rows(reader, key):
    rows = reader.raw(key, [])
    for index, row in enumerate(rows):
        missing = [name for name in ROW_KEYS[key] if not str(row.get(name, "")).strip()]
        if missing:
            raise ParameterError(f"structural-handover.{key}[{index}]: missing {', '.join(missing)}")
    return tuple(rows)


def _texts(reader, key):
    texts = reader.raw(key, [])
    if any(not str(t).strip() for t in texts):
        raise ParameterError(f"structural-handover.{key}: an item is blank")
    return tuple(str(t) for t in texts)


def parse(raw):
    reader = ParameterReader(raw, "structural-handover")
    return Parameters(reader.number("test_load_front_pa", 0, 20000), reader.number("test_load_rear_pa", 0, 20000),
                      reader.text("test_load_source"), _rows(reader, "closed"), _rows(reader, "assumptions"),
                      _texts(reader, "questions"), _texts(reader, "remarks"))
