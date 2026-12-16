"""Validated inputs of the decommissioning plan: destination and recovery of each stream, with their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

STREAMS = ("modules", "inverters", "cables")


@dataclass(frozen=True)
class Stream:
    kind: str
    destination: str
    recovery_pct: float
    source: str


@dataclass(frozen=True)
class Parameters:
    streams: tuple
    cable_kg_per_m: dict  # section as written in the cable list -> kg per metre of run
    cable_source: str


def _stream(reader):
    kind = reader.text("stream")
    if kind not in STREAMS:
        raise ParameterError(f"{reader._where('stream')}: one of {', '.join(STREAMS)}")
    source = str(reader.raw("source", "")).strip()
    if not source:
        raise ParameterError(f"{reader._where('source')}: say where the value comes from")
    return Stream(kind, reader.text("destination"), reader.number("recovery_pct", 0, 100), source)


def parse(raw):
    root = ParameterReader(raw, "decommissioning-plan")
    items = root.raw("streams")
    if not isinstance(items, list):
        raise ParameterError("decommissioning-plan.streams: a list")
    streams = tuple(_stream(ParameterReader(item, f"decommissioning-plan.streams[{i}]")) for i, item in enumerate(items))
    if sorted(s.kind for s in streams) != sorted(STREAMS):
        raise ParameterError(f"decommissioning-plan.streams: one for each of {', '.join(STREAMS)}")
    masses = root.raw("cable_kg_per_m", {}) or {}
    if not isinstance(masses, dict) or any(not isinstance(v, (int, float)) or v <= 0 for v in masses.values()):
        raise ParameterError("decommissioning-plan.cable_kg_per_m: section -> positive mass per metre")
    source = str(root.raw("cable_source", "")).strip()
    if masses and not source:
        raise ParameterError("decommissioning-plan.cable_source: say where the cable masses come from")
    return Parameters(streams, {str(k): float(v) for k, v in masses.items()}, source)
