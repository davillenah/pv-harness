import unittest

from pvharness.modules.energy_yield.rows import domain
from pvharness.modules.energy_yield.production import domain as sizing


def placed(*positions):
    return [dict(across_m=p, size_across_m=1.5) for p in positions]


class RowsTest(unittest.TestCase):
    def test_rows_follow_from_the_placed_modules(self):
        rows = domain.rows_of(placed(-2.5, -2.5, 0.0, 2.5), "A", 30)
        self.assertEqual((rows.count, rows.pitch_m), (3, 2.5))
        self.assertAlmostEqual(rows.slope_m, 1.5 / 0.8660254, places=5)

    def test_the_pitch_carries_no_float_noise_from_the_positions(self):
        rows = domain.rows_of(placed(0.1, 0.1 + 3.265), "A", 30)
        self.assertEqual(rows.pitch_m, 3.265)

    def test_other_surfaces_are_left_out(self):
        modules = placed(0.0, 3.0) + [dict(area="B", across_m=9.0, size_across_m=1.5)]
        self.assertEqual(domain.rows_of(modules, "A", 30).count, 2)

    def test_a_single_row_loses_nothing(self):
        study = domain.run([{}] * 12, None, domain.rows_of(placed(0.0), "A", 30))
        self.assertEqual((study.annual_pct, sum(study.monthly_pct)), (0.0, 0.0))


class DeductionTest(unittest.TestCase):
    def test_the_loss_is_deducted_only_when_a_study_gives_it(self):
        class Losses:
            soiling_pct = mismatch_pct = other_pct = 1.0

        class Parameters:
            losses = Losses()

        base = [0] * 15
        base[9] = 0.98
        without = sizing.fixed_losses(Parameters(), sizing.System(*base))
        with_rows = sizing.fixed_losses(Parameters(), sizing.System(*base, 3.5))
        self.assertNotIn("rows", dict(without))
        self.assertEqual(dict(with_rows)["rows"], 3.5)


if __name__ == "__main__":
    unittest.main()
