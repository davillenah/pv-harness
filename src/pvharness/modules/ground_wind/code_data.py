"""Data of CIRSOC 102-2025 article 4.5.5 and Appendix B, kept with their source in ``cirsoc_102_2025.json``."""
from functools import lru_cache
from pathlib import Path

from pvharness.core.storage import read_json

DATA = Path(__file__).with_name("cirsoc_102_2025.json")


@lru_cache(maxsize=1)
def code():
    return read_json(DATA)
