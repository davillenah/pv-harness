"""The solar resource study does not depend on the installation or the country: one wording per language."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from pvharness.core import clauses, language
from pvharness.modules.solar_resource import figures
from pvharness.modules.solar_resource.presenter import Presenter, words

NAMES = ("azimuth_basis", "azimuth_scope", "local_reference", "mount_height", "source_basis", "source_comparison",
         "tilt_choice", "tilt_reason")


def presenter(project):
    return Presenter(SimpleNamespace(project=project, method=SimpleNamespace(days_per_month=(31,) * 12)), None)


class GenericWordingTest(unittest.TestCase):
    def test_both_languages_have_the_same_clauses_and_figure_labels(self):
        with language.use("es"):
            spanish = words()
        with language.use("en"):
            english = words()
        self.assertEqual(sorted(spanish["clauses"]), sorted(NAMES))
        self.assertEqual(sorted(spanish["clauses"]), sorted(english["clauses"]))
        self.assertEqual(sorted(spanish["figure"]), sorted(english["figure"]))

    def test_no_clause_names_a_country_or_a_kind_of_structure(self):
        for name in ("es", "en"):
            with language.use(name):
                text = " ".join(words()["clauses"].values()).lower()
            for forbidden in ("argentin", "atlas", "existente", "existing", "satelital", "satellite"):
                self.assertNotIn(forbidden, text)

    def test_figure_numbers_follow_the_site_image_of_the_project(self):
        with_image = presenter({"site_image": "site.png"})._figures()
        self.assertEqual([with_image[k] for k in ("FIG_AZIMUTH", "FIG_SEQUENCE", "FIG_DISC", "FIG_MONTHLY")],
                         ["2", "3", "4", "5"])
        self.assertIn("./assets/site.png", with_image["SITE_FIGURE"])
        self.assertIn("1.", with_image["SITE_FIGURE"])
        without = presenter({})._figures()
        self.assertEqual([without[k] for k in ("FIG_AZIMUTH", "FIG_SEQUENCE", "FIG_DISC", "FIG_MONTHLY")],
                         ["1", "2", "3", "4"])
        self.assertEqual((without["SITE_FIGURE"], without["SITE_ANNEX"]), ("", ""))

    def test_a_project_clause_replaces_the_generic_one(self):
        values = {"FIG_DISC": "4", "MOUNT_HEIGHT": "6"}
        with language.use("es"):
            generic = clauses.render({"mount_height": words()["clauses"]["mount_height"]}, values)
        own = clauses.with_clauses({"output_text": {"clauses": {"mount_height": "own wording"}}}, generic)
        self.assertEqual(own["CLAUSE_MOUNT_HEIGHT"], "own wording")


class FiguresTest(unittest.TestCase):
    def test_the_azimuth_and_sequence_figures_are_drawn_in_each_language(self):
        for name in ("es", "en"):
            with language.use(name), tempfile.TemporaryDirectory() as folder:
                labels = words()["figure"]
                azimuth = figures._azimuth(28.0, Path(folder) / "azimuth_plane.png", labels)
                sequence = figures._sequence(Path(folder) / "solar_sequence.png", labels)
                self.assertGreater(azimuth.stat().st_size, 1000)
                self.assertGreater(sequence.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()


class TemplateSetTest(unittest.TestCase):
    def test_a_prefixed_set_has_the_same_markers_and_modules_without_it_keep_the_default(self):
        import re
        from pvharness.core.registry import Registry
        registry = Registry.discover()
        solar = registry.get("solar-resource")
        for name in ("es", "en"):
            default, chosen = solar.template_for(name), solar.template_for(name, "AR-")
            self.assertTrue(chosen.name.startswith("AR-"))
            markers = [set(re.findall(r"@@(\w+)@@", p.read_text(encoding="utf-8"))) for p in (default, chosen)]
            self.assertLessEqual(markers[0], markers[1])
        other = registry.get("module-selection")
        self.assertEqual(other.template_for("en", "AR-"), other.template_for("en"))
