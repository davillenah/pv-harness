import copy
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield import presenter
from pvharness.modules.energy_yield.production import parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "energy-yield.json"


def parsed(emissions):
    raw = copy.deepcopy(read_json(EXAMPLE)["production"])
    raw.pop("emissions", None)
    if emissions is not None:
        raw["emissions"] = emissions
    return parameters.parse(raw)


def results(p, energy=1000.0, accumulated=20000.0):
    study = SimpleNamespace(energy=energy, accumulated=accumulated, yearly=(energy * 0.8, energy * 0.7))
    production = SimpleNamespace(parameters=p, results=SimpleNamespace(study=study))
    return SimpleNamespace(of=lambda name: production)


class EmissionsTest(unittest.TestCase):
    def test_without_the_factor_the_avoided_co2_stays_open(self):
        self.assertIn("co2", presenter.open_topics(results(parsed(None))))

    def test_with_the_factor_it_is_energy_times_factor(self):
        found = results(parsed({"grid_factor_kg_kwh": 0.5, "source": "grid operator", "year": 2025}))
        self.assertNotIn("co2", presenter.open_topics(found))
        with language.use("en"):
            text = presenter._co2(presenter.words(), found)
        self.assertIn("avoids 0.4 t", text)  # 800 kWh of the first year, after its degradation, x 0.5 kg/kWh
        self.assertIn("10 t", text)  # 20000 kWh x 0.5 kg/kWh
        self.assertIn("grid operator, year 2025", text)

    def test_a_factor_without_source_or_out_of_range_is_refused(self):
        for bad in ({"grid_factor_kg_kwh": 0.5, "year": 2025}, {"grid_factor_kg_kwh": 5, "source": "x", "year": 2025}):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parsed(bad)


if __name__ == "__main__":
    unittest.main()
