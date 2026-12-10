"""A project that lists modules which are the methods of different mountings runs the ones that fit its installation."""
import unittest

from pvharness.core import installation
from pvharness.core.errors import HarnessError
from pvharness.core.pipeline import execution_order
from pvharness.core.registry import Registry


def declared(mounting):
    return installation.Installation(mounting, "export", 3, "low", "string", "XX")


class LeaveOutConflictsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = Registry.discover()
        cls.manifests = [registry.get(m) for m in registry.ids()
                         if not registry.get(m).systems or "on-grid" in registry.get(m).systems]

    def ids(self, mounting):
        kept = installation.leave_out_conflicts(self.manifests, declared(mounting))
        return {m.id for m in kept}

    def test_without_a_declared_installation_nothing_is_left_out(self):
        self.assertEqual(len(installation.leave_out_conflicts(self.manifests, None)), len(self.manifests))

    def test_the_list_of_every_module_is_ordered_for_each_mounting_with_a_layout(self):
        for mounting in ("existing-structure", "flat-roof", "pitched-roof", "ground", "carport"):
            kept = installation.leave_out_conflicts(self.manifests, declared(mounting))
            self.assertTrue(execution_order(kept, {"system_type"}), mounting)

    def test_the_method_of_the_mounting_stays_and_the_other_leaves(self):
        self.assertIn("shading", self.ids("existing-structure"))
        self.assertIn("energy-yield", self.ids("existing-structure"))  # its plane losses give way to the shading study
        self.assertIn("energy-yield", self.ids("ground"))
        self.assertNotIn("shading", self.ids("ground"))

    def test_two_that_fit_are_still_reported(self):
        with self.assertRaises(HarnessError):
            execution_order(self.manifests, {"system_type"})


if __name__ == "__main__":
    unittest.main()
