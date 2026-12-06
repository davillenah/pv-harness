"""Open matters the report states in the words of the harness, whatever the project wording says."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.storage import read_json


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def capacity(facts):
    """The statement of both capacities, or nothing when every module supplied is connected."""
    if facts["modules"] == facts["modules_supplied"]:
        return ()
    return (words()["capacity"].format(**facts),)


def unstudied(requirements):
    """Studies that this project did not make: their values are dashes and the report says so."""
    found = [words()[key] for key, name in (("wind_not_studied", "wind.design_basis"),
                                            ("shading_not_studied", "shading.incidence_loss"))
             if name not in requirements]
    return tuple(found)


def figure_text(key):
    return words()[key]
