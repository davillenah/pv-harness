"""What an AC report says and checks depends on the earthing arrangement."""
from pathlib import Path

from pvharness.core import clauses, language
from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json

# arrangement declared in the inputs -> family of wording and of fault protection
FAMILIES = {"TT": "TT", "TN": "TN", "TN-S": "TN", "TN-C": "TN", "TN-C-S": "TN", "IT": "IT"}


def family(arrangement):
    if arrangement not in FAMILIES:
        raise ParameterError(f"ac-design.earthing_system: use one of {', '.join(FAMILIES)}")
    return FAMILIES[arrangement]


def markers(arrangement, values):
    wording = read_json(Path(__file__).parent / f"earthing.{language.current()}.json")
    return clauses.render(wording[family(arrangement)], values)
