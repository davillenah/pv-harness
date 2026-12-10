import unittest

from pvharness.core.errors import ParameterError
from pvharness.shared import adiabatic


class AdiabaticTest(unittest.TestCase):
    def test_k_of_the_formula_matches_the_values_tabulated_by_the_standard(self):
        # Table 43A: Cu PVC 115, Cu XLPE 143, Al PVC 76, Al XLPE 94, Cu PVC above 300 mm2 103
        for material, insulation, section, expected in (("copper", "PVC", 95, 115), ("copper", "XLPE", 95, 143),
                                                         ("aluminium", "PVC", 95, 76), ("aluminium", "XLPE", 95, 94),
                                                         ("copper", "PVC", 400, 103)):
            k = adiabatic.k_factor(material, *adiabatic.temperatures(insulation, section))
            self.assertAlmostEqual(k, expected, delta=0.6, msg=(material, insulation, section))

    def test_minimum_section(self):
        self.assertAlmostEqual(adiabatic.minimum_section(115.0 ** 2 * 50.0 ** 2, 115.0), 50.0)

    def test_unknown_material_insulation_or_temperatures_are_refused(self):
        with self.assertRaises(ParameterError):
            adiabatic.k_factor("gold", 70, 160)
        with self.assertRaises(ParameterError):
            adiabatic.temperatures("paper", 10)
        with self.assertRaises(ParameterError):
            adiabatic.k_factor("copper", 160, 70)


if __name__ == "__main__":
    unittest.main()
