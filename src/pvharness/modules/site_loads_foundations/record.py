"""Adapter: study -> JSON-serialisable record and contract values."""
import json
from dataclasses import asdict


def check_data(check):
    """A check as plain JSON data: tuples become lists, so a saved run and a new run compare equal."""
    return json.loads(json.dumps(asdict(check)))


def build(study):
    return {key: check_data(getattr(study, key)) for key in ("snow", "corrosion", "foundation", "water", "dynamic")}

