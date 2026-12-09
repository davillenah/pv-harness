import unittest

from pvharness.core.errors import SelectionError
from pvharness.core.formatting import grouped
from pvharness.modules.array_layout import context, domain, parameters
from pvharness.modules.array_layout.parameters import PvModule
from pvharness.shared.allowance import Allowance
from pvharness.shared.geometry import Geometry
from tests.support import raw_inputs

GEOMETRY = Geometry(134, 1.5, 0.02, 0.40, 1, 0, "roof", Allowance(0.5, 15.0, 0.10, 1, 0.70))
MODULE = PvModule(2.278, 1.134, 580)
REFERENCE = PvModule(1.722, 1.134, 440)


def compare(configuration="Portrait", geometry=GEOMETRY):
    return domain.compare(MODULE, REFERENCE, geometry, 10.0, configuration)


class ArrayLayoutTest(unittest.TestCase):
    def test_adopted_option_follows_the_selected_configuration(self):
        self.assertEqual(compare("Portrait").adopted, "B")
        self.assertEqual(compare("Landscape").adopted, "A")

    def test_counts(self):
        study = compare()
        self.assertEqual([study.options[k].layout.count for k in "AB"], [57, 114])

    def test_pitch_and_rise(self):
        study = compare()
        self.assertAlmostEqual(study.chosen.pitch_m, 1.154)
        self.assertAlmostEqual(study.high_edge_rise_m, 0.3956, places=3)

    def test_inadmissible_configuration_is_rejected(self):
        narrow = Geometry(134, 1.5, 0.02, 0.0, 1, 0, "roof", GEOMETRY.allowance)
        with self.assertRaisesRegex(SelectionError, "not admissible"):
            compare("Portrait", narrow)

    def test_context_is_built_from_published_values(self):
        values = {"array.tilt": 10, "array.azimuth": 28, "site.latitude": -34, "site.longitude": -58,
                  "pv_module.length": 2.278, "pv_module.width": 1.134, "pv_module.power": 580,
                  "pv_module.model": "m",
                  "structure.geometry": {"length_m": 134, "width_m": 1.5, "gap_m": 0.02, "max_overhang_m": 0.4,
                                         "max_rows": 1, "modules_removed": 0, "mounting_type": "roof",
                                         "allowance": {"end_clearance_min_m": 0.5, "rail_segment_max_m": 15,
                                                       "expansion_break_gap_m": 0.1, "walkway_count": 1,
                                                       "walkway_width_m": 0.7}}}
        self.assertEqual(context.build(values).geometry.allowance.walkway_count, 1)

    def test_a_layout_that_differs_from_the_3d_support_is_an_open_matter(self):
        from types import SimpleNamespace as N
        from pvharness.modules.array_layout.module import ArrayLayoutModule
        text = N(text={"areas": {"support_mismatch": "{what}: {support} vs {layout}"}})
        same = N(context=N(support_count=60, support_tilt=10.0, tilt=10.0), plan=N(count=60))
        other = N(context=N(support_count=115, support_tilt=10.0, tilt=10.0), plan=N(count=60))
        self.assertEqual(ArrayLayoutModule._support_matters(text, same), [])
        self.assertEqual(ArrayLayoutModule._support_matters(text, other), ["count: 115 vs 60"])
        self.assertEqual(ArrayLayoutModule._support_matters(text, N(context=N(support_count=None, support_tilt=None, tilt=10.0),
                                                                     plan=N(count=60))), [])

    def test_reference_module_parameters(self):
        self.assertEqual(parameters.parse(raw_inputs("array-layout")).reference_module, REFERENCE)

    def test_thousands_separator(self):
        self.assertEqual(grouped(2278), "2.278")
        self.assertEqual(grouped(998.4, 1), "998,4")


if __name__ == "__main__":
    unittest.main()
