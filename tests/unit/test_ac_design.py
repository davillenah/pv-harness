import unittest
from dataclasses import replace

from pvharness.core.errors import ParameterError, SelectionError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.ac import domain, parameters
from tests.support import raw_inputs, raw_part

SOURCE = domain.Source(2, 45.5, 50, 400, 240)


class AcDesignTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_part("ac"))

    def test_reference_feeder(self):
        study = domain.run(self.p, SOURCE)
        self.assertEqual((study.breaker_a, study.main_breaker_a, study.ct_primary_a), (63, 125, 500))
        self.assertTrue(study.coordinated and study.drop_ok)
        self.assertAlmostEqual(study.drop_pct, 0.477, places=3)

    def test_nominal_current_loses_less_than_maximum_current(self):
        study = domain.run(self.p, SOURCE)
        self.assertLess(study.loss_pct, study.drop_pct)

    def test_larger_inverter_is_reported_as_not_coordinated(self):
        self.assertFalse(domain.run(self.p, domain.Source(1, 75.8, 83.4, 400, 240)).coordinated)

    def test_load_beyond_the_transformer_list_fails(self):
        with self.assertRaises(SelectionError):
            domain.run(self.p, domain.Source(2, 45.5, 50, 400, 2000))


if __name__ == "__main__":
    unittest.main()


def feeder_raw(cables=None, **feeder):
    base = {"length_m": 50, "conductor": "copper", "resistance_temperature_c": 90, "max_drop_pct": 3.0, "max_drop_source": "test",
            "cables": cables or [{"section_mm2": 25, "resistance_ohm_km": 0.927, "ampacity_a": None}],
            "insulation": "XLPE", "method": "C", "ambient_c": 40}
    return {"feeder": dict(base, **feeder),
            "protection": {"breaker_ratings_a": [63, 80, 100, 125], "breaker_margin": 1.25, "curve": "C",
                           "short_circuit_ka": 10, "inverter_fault_factor": 1.2,
                           "conventional_current_factor": 1.45, "overload_limit_factor": 1.45,
                           "overload_source": "IEC 60898-1 and IEC 60364-4-43"},
            "metering": {"ct_primaries_a": [100, 200, 500], "ct_secondary_a": 5, "ct_margin": 1.25},
            "nominal_voltage_v": 380, "output_text": {}}


class DerivedFeederAmpacityTest(unittest.TestCase):
    """The ampacity of a feeder cable comes from the stored tables for how it runs; only the way of running is asked."""

    def resolved(self, **feeder):
        p = parameters.parse(feeder_raw(**feeder))
        return domain.resolved_cables(replace(p, tables=cable_tables.load_feeder()))

    def test_the_table_value_is_corrected_for_the_ambient(self):
        self.assertAlmostEqual(self.resolved()[0].ampacity_a, 119 * 0.91)  # XLPE, method C, 25 mm2, 40 C

    def test_pvc_and_the_method_change_the_value(self):
        self.assertAlmostEqual(self.resolved(insulation="PVC", ambient_c=30)[0].ampacity_a, 96)
        self.assertAlmostEqual(self.resolved(method="E", ambient_c=30)[0].ampacity_a, 127)

    def test_the_conventional_current_is_checked_against_the_conductor(self):
        study = domain.run(replace(parameters.parse(feeder_raw()), tables=cable_tables.load_feeder()), SOURCE)
        self.assertAlmostEqual(study.i2_a, study.breaker_a * 1.45)
        self.assertAlmostEqual(study.i2_limit_a, study.cable.ampacity_a * 1.45)

    def test_a_breaker_whose_i2_exceeds_the_limit_is_not_coordinated(self):
        raw = feeder_raw()
        raw["protection"]["conventional_current_factor"] = 1.6
        raw["protection"]["overload_limit_factor"] = 1.45
        raw["protection"]["breaker_ratings_a"] = [63, 125]
        raw["feeder"]["cables"] = [{"section_mm2": 25, "resistance_ohm_km": 0.927, "ampacity_a": 64}]
        for key in ("insulation", "method", "ambient_c"):
            del raw["feeder"][key]
        study = domain.run(parameters.parse(raw), SOURCE)
        self.assertGreater(study.i2_a, study.i2_limit_a)
        self.assertFalse(study.coordinated)

    def test_the_limits_of_the_overload_check_are_required_inputs(self):
        raw = feeder_raw()
        del raw["protection"]["overload_limit_factor"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_the_ampacity_parts_multiply_to_the_ampacity(self):
        p = parameters.parse(feeder_raw())
        tables = cable_tables.load_feeder()
        study = domain.run(replace(p, tables=tables), SOURCE)
        base, ambient, grouping = study.ampacity_parts
        self.assertAlmostEqual(base * ambient * grouping, study.cable.ampacity_a)

    def test_bunched_circuits_reduce_the_value(self):
        self.assertAlmostEqual(self.resolved(ambient_c=30, circuits=3)[0].ampacity_a, 119 * 0.7)

    def test_a_declared_ampacity_is_kept(self):
        cables = [{"section_mm2": 25, "resistance_ohm_km": 0.927, "ampacity_a": 90}]
        self.assertEqual(self.resolved(cables=cables)[0].ampacity_a, 90)

    def test_without_the_way_of_running_the_value_is_requested_not_guessed(self):
        raw = feeder_raw()
        del raw["feeder"]["method"]
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def test_a_declared_cable_needs_no_way_of_running(self):
        raw = feeder_raw(cables=[{"section_mm2": 25, "resistance_ohm_km": 0.927, "ampacity_a": 90}])
        for key in ("insulation", "method", "ambient_c"):
            del raw["feeder"][key]
        self.assertIsNone(parameters.parse(raw).feeder.install)

    def test_unknown_method_or_insulation_is_refused(self):
        for key, value in (("method", "Z"), ("insulation", "rubber")):
            with self.assertRaises(ParameterError):
                parameters.parse(feeder_raw(**{key: value}))

    def test_an_ambient_outside_the_table_is_refused(self):
        with self.assertRaises(ParameterError):
            self.resolved(ambient_c=75, insulation="PVC")  # PVC has no factor above 60 C

    def test_a_section_that_the_table_lacks_is_refused(self):
        cables = [{"section_mm2": 120, "resistance_ohm_km": 0.2, "ampacity_a": None}]
        with self.assertRaises(ParameterError):
            self.resolved(cables=cables)

    def test_without_tables_it_is_an_error(self):
        with self.assertRaises(ParameterError):
            domain.resolved_cables(parameters.parse(feeder_raw()))
