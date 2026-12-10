import tempfile
import unittest

from pvharness.modules.battery_circuit import domain as battery
from pvharness.modules.battery_circuit import parameters as battery_parameters
from pvharness.modules.energy_yield.rows import domain as rows
from pvharness.modules.surface_planes import domain as planes
from pvharness.shared import hourly
from tests.integration.test_examples import run

MONTHS = [dict(delta=-23.0, ws=106.0, H=7.0, Hd=2.0, days=31), dict(delta=23.0, ws=74.0, H=2.5, Hd=1.0, days=30)]
REFERENCE = hourly.Plane(-35.0, 30, 0, 0.2)


def placed(area, *positions):
    return [dict(area=area, across_m=p, size_across_m=1.5) for p in positions]


class RowFieldAuditTest(unittest.TestCase):
    def test_every_surface_is_studied(self):
        areas = [dict(id="a", spaced=True, row_bearing_deg=90), dict(id="b", spaced=True, row_bearing_deg=90)]
        field = rows.run_field(MONTHS, REFERENCE, areas, placed("a", 0.0) + placed("b", 0.0, 1.8, 3.6))
        self.assertGreater(field.annual_pct, 0)

    def test_contiguous_positions_are_not_read_as_rows(self):
        field = rows.run_field(MONTHS, REFERENCE, [dict(id="a")], placed("a", 0.0, 1.31))
        self.assertEqual((field.annual_pct, field.surfaces[0].reason), (None, rows.COPLANAR))

    def test_rows_oblique_to_the_azimuth_have_no_method(self):
        areas = [dict(id="a", spaced=True, row_bearing_deg=60)]
        field = rows.run_field(MONTHS, REFERENCE, areas, placed("a", 0.0, 3.0))
        self.assertEqual(field.surfaces[0].reason, rows.BEARING)


class PlanesAuditTest(unittest.TestCase):
    def test_the_effect_of_another_plane_changes_with_the_month(self):
        study = planes.run(MONTHS, REFERENCE, [dict(name="w", kwp=1.0, tilt_deg=30, azimuth_deg=270)])
        self.assertGreater(abs(study.monthly_ratio[0] - study.monthly_ratio[1]), 0.05)


class BatteryAuditTest(unittest.TestCase):
    def test_a_failing_conductor_is_not_published(self):
        from tests.unit.test_battery_circuit import RAW
        raw = dict(RAW, cable=dict(RAW["cable"], options=[dict(section_mm2=16, ampacity_a=80)]))
        self.assertFalse(battery.run(battery_parameters.parse(raw), 3.0, 4.0).cable_ok)

    def test_the_surge_of_the_loads_is_an_open_matter(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("rural-off-grid-roof", "en", temp)
            circuit = next(r for r in reports if r.module_id == "battery-circuit")
            self.assertTrue(any("starting peak" in m for m in circuit.blockers))


if __name__ == "__main__":
    unittest.main()
