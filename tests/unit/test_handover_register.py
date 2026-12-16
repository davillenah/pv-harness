"""Equipment, certificate and warranty register (CHG-265)."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.handover_register import domain, parameters

RAW = {"certificates": {"modules": ["IEC 61215"], "inverters": ["IEC 62109-1"], "source": "tender"},
       "warranty": {"inverter_years": 10, "source": "datasheet"}}
SHEET = {"brand": "B", "model": "M", "product_warranty_years": 12, "performance_warranty_years": 25}
STRINGS = [{"string": "S1", "inverter": 1, "modules": ["M001", "M002"]},
           {"string": "S2", "inverter": 2, "modules": ["M003"]}]


class HandoverRegisterTest(unittest.TestCase):
    def test_every_module_gets_a_row_in_the_order_of_its_string(self):
        r = domain.run(parameters.parse(RAW), SHEET, {"brand": "I", "model": "X"}, 2, STRINGS)
        self.assertEqual(r.modules, (("S1", 1, "M001"), ("S1", 1, "M002"), ("S2", 2, "M003")))
        self.assertEqual(r.inverters, (1, 2))
        modules, inverters = r.equipment
        self.assertEqual((modules.quantity, modules.product_warranty_years, modules.certificates), (3, 12, ("IEC 61215",)))
        self.assertEqual((inverters.quantity, inverters.product_warranty_years), (2, 10))
        self.assertEqual(r.open_warranties, [])

    def test_an_undeclared_inverter_warranty_stays_open(self):
        raw = {**RAW, "warranty": {}}
        r = domain.run(parameters.parse(raw), SHEET, {}, 1, STRINGS)
        self.assertEqual(r.open_warranties, ["inverters"])

    def test_certificates_are_a_list_with_its_source(self):
        for change in ({"modules": []}, {"source": ""}, {"inverters": "IEC 62109"}):
            raw = {**RAW, "certificates": {**RAW["certificates"], **change}}
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(raw)
        with self.assertRaises(ParameterError):
            parameters.parse({**RAW, "warranty": {"inverter_years": 5}})


if __name__ == "__main__":
    unittest.main()
