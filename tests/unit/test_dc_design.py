import unittest

from pvharness.core.errors import ParameterError
from pvharness.knowledge import cable_tables
from pvharness.modules.electrical_design.dc import context, domain, parameters
from pvharness.shared import cable_ampacity
from tests.support import raw_inputs, raw_part

MODULE = domain.Module(580, 43.0, 13.49, 14.24, 25, 55.0, 46.2, 38.3)
INVERTER = domain.Inverter(1000, 150, 850, 360, 36, 55, 3, 2)
PLAN = ((15, 15, 14, 14), (14, 14, 14, 14))


def site(plan=PLAN, length=134.0):
    return domain.Site(MODULE, INVERTER, plan, 1.154, length, 1.25, cable_tables=cable_tables.load())


class DcDesignTest(unittest.TestCase):
    def setUp(self):
        self.p = parameters.parse(raw_part("dc"))

    def test_string_limits(self):
        bounds = domain.limits(MODULE, INVERTER)
        self.assertEqual((bounds.max_by_voltage, bounds.max_by_mppt, bounds.min_full_load), (18, 18, 10))

    def test_strings_cover_the_row_without_overlap(self):
        strings = domain.run(self.p, site()).strings
        self.assertEqual([s.first for s in strings][1:], [s.last + 1 for s in strings][:-1])
        self.assertEqual(strings[-1].last, 114)

    def test_inverter_position_follows_the_structure_length(self):
        self.assertEqual(domain.run(self.p, site(length=200.0)).inverter_x_m, 100.0)

    def test_section_meets_the_drop_limit(self):
        study = domain.run(self.p, site())
        self.assertTrue(study.drop_ok)
        self.assertGreaterEqual(study.section_mm2, self.p.cable.minimum_section_mm2)

    def test_too_long_strings_are_reported(self):
        self.assertFalse(domain.run(self.p, site(((20, 20),))).voltages_ok)

    def test_missing_catalogue_data_is_explained(self):
        with self.assertRaisesRegex(ParameterError, "imp_a"):
            context.build({"pv_module.datasheet": {"id": "X", "voc_v": 1, "vmp_v": 1, "isc_a": 1, "series_fuse_a": 1,
                                                   "g_pmax_pct": 1, "g_voc_pct": 1, "max_voltage_v": 1},
                           "pv_module.electrical": {}, "inverter.unit": {}})


class LeapfrogTest(unittest.TestCase):
    """Leapfrog wiring: both ends of the string at the inverter, the cable of each jump is a declared value."""

    def test_both_ends_stand_at_the_near_end(self):
        site = domain.Site(MODULE, INVERTER, PLAN, 1.0, 100.0, 1.25)
        self.assertEqual(domain.string_ends(site, 0.0, 11, 15), [10.0, 15.0])
        self.assertEqual(domain.string_ends(site, 0.0, 11, 15, leapfrog=True), [10.0, 10.0])



if __name__ == "__main__":
    unittest.main()


class ExtraCableLengthTest(unittest.TestCase):
    """The extra cable of a string is derived from the heights unless the user declares it; it is never asked."""

    def parsed(self, extra):
        raw = {"cable": {"extra_length_m": extra, "max_drop_pct": 1.5, "max_drop_source": "test", "resistivity_ohm_mm2_m": 0.0172,
                         "conductor_temperature_c": 90, "ambient_under_modules_c": 60, "sections_mm2": [4, 6, 10],
                         "minimum_section_mm2": 4, "ampacity_30c_a": 30, "temperature_factor": 0.71, "ampacity_source": "test",
                         "bonding_section_mm2": 4},
               "output_text": {},
               "inverter_position": {"ratio_of_length": 0.5, "description": "centre", "height_m": 1.5}}
        return parameters.parse(raw)

    def high_site(self, height):
        return domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25, mount_height_m=height)

    def test_an_empty_value_is_accepted_and_means_derive(self):
        self.assertIsNone(self.parsed(None).cable.extra_length_m)

    def test_the_vertical_run_of_both_conductors_is_added_to_every_string(self):
        declared, derived = self.parsed(0.0), self.parsed(None)
        base = domain.run(declared, self.high_site(6.0)).strings
        study = domain.run(derived, self.high_site(6.0)).strings
        rise = 2 * (6.0 - derived.position.height_m)
        self.assertTrue(all(abs(b.length_m + rise - s.length_m) < 1e-9 for b, s in zip(base, study)))

    def test_a_declared_value_wins_over_the_derived_one(self):
        study = domain.run(self.parsed(3.0), self.high_site(6.0)).strings
        flat = domain.run(self.parsed(3.0), self.high_site(0.0)).strings
        self.assertEqual([s.length_m for s in study], [s.length_m for s in flat])

    def test_modules_below_the_inverter_add_nothing(self):
        derived = self.parsed(None)
        self.assertEqual(domain.extra_length(self.high_site(1.0), derived.cable, 1.5), 0.0)

    def test_a_text_is_still_not_a_number(self):
        with self.assertRaises(ParameterError):
            self.parsed("long")


def cable_raw(**changes):
    cable = {"extra_length_m": None, "max_drop_pct": 1.5, "max_drop_source": "test", "resistivity_ohm_mm2_m": 0.0172, "conductor_temperature_c": 120,
             "ambient_under_modules_c": 60, "sections_mm2": [4, 6, 10, 16, 25], "minimum_section_mm2": 4,
             "ampacity_30c_a": None, "temperature_factor": None, "bonding_section_mm2": 4, "installation": "free_air"}
    return {"cable": dict(cable, **changes), "output_text": {},
            "inverter_position": {"ratio_of_length": 0.5, "description": "centre", "height_m": 1.5}}


class DerivedAmpacityTest(unittest.TestCase):
    """The ampacity comes from the stored cable tables unless the inputs declare it: it is never asked."""

    def run_with(self, factor=1.25, **changes):
        """A drop limit that 4 mm2 meets at 120 C, so the ampacity alone decides the section."""
        site = domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, factor, cable_tables=cable_tables.load())
        return domain.run(parameters.parse(cable_raw(**dict({"max_drop_pct": 5.0}, **changes))), site)

    def test_the_table_value_is_used_at_the_base_ambient(self):
        study = self.run_with()
        self.assertEqual((study.section_mm2, study.ampacity_a, study.ampacity_factor), (4, 55, 1.0))

    def test_a_hotter_ambient_applies_the_factor_of_the_table(self):
        self.assertAlmostEqual(self.run_with(ambient_under_modules_c=70).ampacity_a, 55 * 0.91)

    def test_between_two_rows_the_factor_is_interpolated(self):
        self.assertAlmostEqual(self.run_with(ambient_under_modules_c=75).ampacity_a, 55 * 0.865)

    def test_a_cooler_ambient_gets_no_credit(self):
        self.assertEqual(self.run_with(ambient_under_modules_c=40).ampacity_a, 55)

    def test_the_installation_chooses_the_column(self):
        self.assertEqual(self.run_with(installation="surface").ampacity_a, 52)
        self.assertEqual(self.run_with(installation="adjacent_surface").ampacity_a, 44)

    def test_the_section_must_carry_the_design_current(self):
        study = self.run_with(factor=5.0)  # 14.24 A x 5 = 71 A: neither 4 mm2 (55 A) nor 6 mm2 (70 A) carries it
        self.assertEqual((study.section_mm2, study.ampacity_a, study.ampacity_ok), (10, 98, True))

    def test_when_no_section_carries_it_the_largest_is_reported_as_failing(self):
        study = self.run_with(factor=20.0)
        self.assertEqual((study.section_mm2, study.ampacity_ok), (25, False))

    def test_a_declared_ampacity_without_its_source_is_refused(self):
        with self.assertRaises(ParameterError):
            self.run_with(ampacity_30c_a=30, temperature_factor=0.5)

    def test_the_declared_pair_still_wins(self):
        study = self.run_with(ampacity_30c_a=30, temperature_factor=0.5, ampacity_source="test")
        self.assertEqual((study.ampacity_a, study.ampacity_base_a, study.ampacity_factor), (15, 30, 0.5))

    def test_a_bifacial_gain_raises_the_design_and_reverse_currents(self):
        plain = self.run_with()
        rear = self.run_with(bifacial_current_gain_pct=10, bifacial_current_gain_source="test")
        self.assertAlmostEqual(rear.design_current_a, plain.design_current_a * 1.1)
        self.assertAlmostEqual(rear.reverse_current_a, plain.reverse_current_a * 1.1)

    def test_a_bifacial_gain_without_its_source_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(bifacial_current_gain_pct=10))

    def test_without_a_bifacial_gain_nothing_changes(self):
        self.assertEqual(parameters.parse(cable_raw()).cable.bifacial_gain_pct, 0.0)

    def test_half_a_declaration_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(ampacity_30c_a=30))

    def test_the_stored_values_are_for_a_120_c_cable_only(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(conductor_temperature_c=90))

    def test_an_unknown_installation_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(installation="buried"))

    def test_an_ambient_beyond_the_table_is_refused(self):
        with self.assertRaises(ParameterError):
            self.run_with(ambient_under_modules_c=120)

    def test_without_tables_the_derivation_is_an_error_not_a_guess(self):
        bare = domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25)
        with self.assertRaises(ParameterError):
            domain.run(parameters.parse(cable_raw()), bare)


class CableTablesTest(unittest.TestCase):
    def test_the_stored_tables_load_in_the_pure_structure(self):
        tables = cable_tables.load()
        self.assertEqual(tables.base_a["free_air"][25], 176)
        self.assertEqual(cable_ampacity.temperature_factor(tables, 60), 1.0)
        self.assertEqual(sorted(tables.base_a), sorted(cable_ampacity.INSTALLATIONS))


class HotResistivityTest(unittest.TestCase):
    """CHG-114: the drop uses the copper resistivity at the conductor temperature, from its value at 20 C."""

    def test_the_linear_law_of_iec_60228(self):
        from pvharness.shared import adiabatic
        self.assertAlmostEqual(adiabatic.resistivity_at(0.0172, 120, "copper") / 0.0172, 1.393, places=3)
        self.assertAlmostEqual(adiabatic.resistivity_at(0.0172, 90, "copper") / 0.0172, 1.275, places=3)
        self.assertAlmostEqual(adiabatic.resistivity_at(0.0172, 20, "copper"), 0.0172)

    def test_the_string_drop_grows_with_the_conductor_temperature(self):
        site = domain.Site(MODULE, INVERTER, PLAN, 1.154, 134.0, 1.25, cable_tables=cable_tables.load())
        import dataclasses
        cable = parameters.parse(cable_raw()).cable
        hot = domain.build_strings(site, cable, 67.0)[0].drops[4]
        cool = domain.build_strings(site, dataclasses.replace(cable, conductor_temperature_c=20), 67.0)[0].drops[4]
        self.assertAlmostEqual(hot / cool, (234.5 + 120) / (234.5 + 20))

    def test_a_resistivity_already_hot_is_refused(self):
        with self.assertRaises(ParameterError):
            parameters.parse(cable_raw(resistivity_ohm_mm2_m=0.0225))


class RowsTest(unittest.TestCase):
    """Audit 2026-12-10: in a layout of parallel rows a string runs along its own row, not along one long line."""

    def test_a_string_of_the_second_row_adds_the_row_pitch_only(self):
        site = domain.Site(MODULE, INVERTER, PLAN, 1.0, 10.0, 1.25, per_row=10, row_pitch_m=4.0)
        self.assertEqual(domain.string_ends(site, 0.0, 11, 15), [0.0 + 4.0, 5.0 + 4.0])
        self.assertEqual(domain.string_ends(site, 0.0, 1, 5), [0.0, 5.0])

    def test_without_rows_the_line_holds(self):
        site = domain.Site(MODULE, INVERTER, PLAN, 1.0, 10.0, 1.25)
        self.assertEqual(domain.string_ends(site, 0.0, 11, 15), [10.0, 15.0])
