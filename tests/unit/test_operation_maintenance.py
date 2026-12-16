"""Operation and maintenance manual: yearly occurrences, effort and spare quantities follow the design."""
import unittest

from pvharness.core.errors import ParameterError
from pvharness.modules.operation_maintenance import domain, module, parameters

COUNTS = dict(modules=200, strings=10, inverters=2, system=1)
TASK = dict(group="g", task="t", applies_to="modules", every_months=6, hours_per_unit=0.05, source="s")
SPARE = dict(item="i", applies_to="modules", percent=1, minimum=1, source="s")


def raw(tasks=(TASK,), spares=(SPARE,)):
    return dict(tasks=list(tasks), spares=list(spares))


class OperationMaintenanceTest(unittest.TestCase):
    def test_effort_is_units_times_occurrences_times_hours(self):
        study = domain.run(parameters.parse(raw((TASK, dict(TASK, applies_to="system", every_months=12,
                                                                 hours_per_unit=4)))), COUNTS)
        self.assertEqual([t.per_year for t in study.tasks], [2, 1])
        self.assertAlmostEqual(study.tasks[0].hours_per_year, 20)
        self.assertAlmostEqual(study.annual_hours, 24)

    def test_spares_round_up_and_keep_the_minimum(self):
        spares = (SPARE, dict(SPARE, percent=1.5), dict(SPARE, applies_to="strings", percent=10, minimum=4))
        study = domain.run(parameters.parse(raw(spares=spares)), COUNTS)
        self.assertEqual([s.quantity for s in study.spares], [2, 3, 4])

    def test_counts_come_from_the_design(self):
        found = module.counts({"layout.module_count": 204, "dc.strings": [{}] * 12, "inverter.units": 2})
        self.assertEqual(found, dict(modules=204, strings=12, inverters=2, system=1))

    def test_invalid_inputs_are_refused(self):
        for bad in (raw(tasks=()), raw((dict(TASK, applies_to="roof"),)), raw((dict(TASK, source=""),)),
                    raw(spares=(dict(SPARE, source=" "),)), raw((dict(TASK, every_months=0),))):
            with self.subTest(bad=bad), self.assertRaises(ParameterError):
                parameters.parse(bad)
