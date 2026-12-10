import re
import tempfile
import unittest
from pathlib import Path

from pvharness.core.storage import read_json
from tests.integration.test_examples import run
from tests.support import ROOT


class ExampleWordingAuditTest(unittest.TestCase):
    def reports(self, name):
        with tempfile.TemporaryDirectory() as temp:
            run(name, "en", temp)
            return {p.parent.name: p.read_text(encoding="utf-8") for p in Path(temp).rglob("report.md")}

    def test_an_exporting_roof_claims_nothing_of_another_installation(self):
        found = self.reports("ground-mounted")
        for module in ("electrical-design", "energy-yield", "solar-resource"):
            for claim in ("existing earth grid", "(client data)", "sizing of the battery bank", "Argentine"):
                self.assertNotIn(claim, found[module], f"{module}: {claim}")

    def test_example_reports_say_their_data_is_invented(self):
        for name, report in self.reports("ground-mounted").items():
            self.assertIn("Invented input data", report, name)

    def test_the_solar_study_assumes_no_existing_structure_elsewhere(self):
        self.assertNotIn("existing structure", self.reports("ground-mounted")["solar-resource"])

    def test_hybrid_wording_does_not_assume_export(self):
        modules = ROOT / "src" / "pvharness" / "modules"
        for module in ("electrical_design", "energy_yield"):
            hybrid = read_json(modules / module / "installation.en.json")["connection"]["options"]["hybrid"]
            text = " ".join(hybrid.values())
            self.assertIsNone(re.search(r"is delivered to the (utility )?grid|with export of the surplus", text), module)


if __name__ == "__main__":
    unittest.main()
