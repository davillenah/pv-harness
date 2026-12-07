"""Where the inverters stand relative to the layout frame. The layout owns the value; the DC design reads it."""
from dataclasses import dataclass

from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class InverterPosition:
    ratio_of_length: float  # along the reference structure axis, from its start (0) to its end (1)
    description: str
    height_m: float


def parse(raw, path):
    """Validated position, or None when the layout does not declare one."""
    if raw is None:
        return None
    reader = ParameterReader(raw, path)
    return InverterPosition(reader.number("ratio_of_length", 0, 1), reader.text("description"),
                            reader.number("height_m", 0, 20))


def publish(position):
    """Contract value of `layout.inverter_position`."""
    return dict(ratio_of_length=position.ratio_of_length, description=position.description,
                height_m=position.height_m, frame="layout.frame")


def read(value):
    return InverterPosition(value["ratio_of_length"], value["description"], value["height_m"])
