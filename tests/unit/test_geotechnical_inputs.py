"""The geotechnical survey is received as a data block from the specialist (CHG-271)."""
import unittest

from pvharness.core import language
from pvharness.core.errors import ParameterError
from pvharness.modules.site_loads_foundations import parameters, presenter

SURVEY = {"report": "GT-1", "soil": "silty clay", "groundwater_depth_m": 2, "allowable_bearing_kpa": 120,
          "source": "survey"}


class GeotechnicalInputsTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(language.use("en"))

    def test_a_declared_survey_is_stated_as_received(self):
        p = parameters.parse({"geotechnical": SURVEY})
        text = presenter._geotechnical(p.geotechnical, presenter.words())
        self.assertIn("GT-1", text)
        self.assertIn("2 m deep", text)
        self.assertIn("120 kPa", text)
        self.assertIn("Geotechnical survey: survey.", presenter._sources(p, presenter.words()))

    def test_without_a_survey_it_is_an_open_matter(self):
        p = parameters.parse({})
        self.assertIsNone(p.geotechnical)
        self.assertIn("not declared", presenter._geotechnical(None, presenter.words()))

    def test_the_survey_needs_its_source(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"geotechnical": {**SURVEY, "source": ""}})


if __name__ == "__main__":
    unittest.main()
