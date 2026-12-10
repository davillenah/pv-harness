"""Wording of the harness for this module, by language."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")
