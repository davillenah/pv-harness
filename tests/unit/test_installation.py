import unittest

from pvharness.core import installation
from pvharness.core.errors import ProjectError
from pvharness.core.registry import Registry

RAW = dict(mounting="pitched-roof", connection="export", phases=1, voltage="low", inverter="string", country="XX")


class InstallationTest(unittest.TestCase):
    def test_a_project_may_leave_it_undeclared(self):
        self.assertIsNone(installation.parse(None, "on-grid"))

    def test_unknown_values_are_refused(self):
        with self.assertRaisesRegex(ProjectError, "mounting"):
            installation.parse(dict(RAW, mounting="balloon"), "on-grid")

    def test_the_connection_agrees_with_the_system_type(self):
        with self.assertRaisesRegex(ProjectError, "connection"):
            installation.parse(RAW, "off-grid")

    def test_a_module_without_a_method_says_why(self):
        manifest = Registry.discover().get("electrical-design")
        project = installation.parse(dict(RAW, phases=2), "on-grid")
        reason = installation.skip_reason(manifest, project, {}, "en")
        self.assertIn("phases «2»", reason)

    def test_missing_results_are_traced_to_their_module(self):
        manifest = Registry.discover().get("array-layout")
        reason = installation.skip_reason(manifest, None, {"array.tilt": "solar-resource"}, "es")
        self.assertIn("solar-resource", reason)

    def test_wording_of_another_installation_stays_open(self):
        manifest = Registry.discover().get("module-selection")
        project = installation.parse(RAW, "on-grid")
        self.assertIsNotNone(installation.wording_matter(manifest, project, "es"))

    def test_user_areas_stay_open_where_the_method_ignores_them(self):
        values = {"layout.frame": dict(user_defined=True)}
        registry = Registry.discover()
        self.assertIsNotNone(installation.areas_matter(registry.get("wind-action"), values, "en"))
        self.assertIsNone(installation.areas_matter(registry.get("array-layout"), values, "en"))
        self.assertIsNone(installation.areas_matter(registry.get("wind-action"), {}, "es"))


if __name__ == "__main__":
    unittest.main()
