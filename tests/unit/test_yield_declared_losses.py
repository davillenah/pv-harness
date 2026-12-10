import copy
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core.errors import ParameterError
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield import presenter
from pvharness.modules.energy_yield.production import domain, parameters

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "ground-mounted" / ".pvharness" / "inputs" / "energy-yield.json"
OPTIONAL = ("lid_pct", "quality_pct", "unavailability_pct", "auxiliary_pct", "module_source", "operation_source")


def parsed(**losses):
    raw = copy.deepcopy(read_json(EXAMPLE)["production"])
    for key in OPTIONAL:
        raw["losses"].pop(key, None)
    raw["losses"].update(losses)
    return parameters.parse(raw)


def results(p):
    production = SimpleNamespace(parameters=p)
    return SimpleNamespace(of=lambda name: production)


SYSTEM = SimpleNamespace(rows_loss_pct=None, obstacle_loss_pct=None, incidence_loss_pct=1.0, dc_loss_pct=1.0,
                         inverter_efficiency=0.98, ac_loss_pct=0.5)
MODULE = dict(lid_pct=1.5, quality_pct=0.5, module_source="datasheet")
OPERATION = dict(unavailability_pct=1.0, auxiliary_pct=0.2, operation_source="operator")


class DeclaredLossesTest(unittest.TestCase):
    def test_declared_losses_enter_the_chain(self):
        found = dict(domain.fixed_losses(parsed(**MODULE, **OPERATION), SYSTEM))
        self.assertEqual((found["lid"], found["quality"], found["unavailability"], found["auxiliary"]), (1.5, 0.5, 1.0, 0.2))

    def test_undeclared_losses_stay_out_and_open(self):
        p = parsed()
        self.assertFalse({"lid", "quality", "unavailability", "auxiliary"} & dict(domain.fixed_losses(p, SYSTEM)).keys())
        topics = presenter.open_topics(results(p))
        self.assertIn("lid_quality", topics)
        self.assertIn("availability", topics)

    def test_each_pair_closes_its_open_aspect(self):
        topics = presenter.open_topics(results(parsed(**MODULE)))
        self.assertNotIn("lid_quality", topics)
        self.assertIn("availability", topics)

    def test_a_pair_is_declared_whole_and_with_its_source(self):
        for bad in ({"lid_pct": 1.0}, {"lid_pct": 1.0, "quality_pct": 0.0}, {"unavailability_pct": 1.0, "auxiliary_pct": 0.1}):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parsed(**bad)


if __name__ == "__main__":
    unittest.main()
