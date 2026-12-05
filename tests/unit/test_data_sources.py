import tempfile
import unittest

from pvharness.core.errors import DataSourceError
from pvharness.core.services import CachedSource, OfflineTransport
from pvharness.modules.solar_resource import pvgis
from tests.support import ReplayTransport

SETTINGS = pvgis.Settings("https://example.invalid/PVcalc", "PVGIS-SARAH2")


class PvgisTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = directory.name

    def test_aspect_is_measured_from_south(self):
        self.assertEqual(pvgis.aspect_of(31), -149)
        self.assertEqual(pvgis.aspect_of(0), -180)
        self.assertEqual(pvgis.aspect_of(180), 0)

    def test_answers_are_cached_and_reused_offline(self):
        transport = ReplayTransport()
        first = pvgis.fetch(CachedSource(self.directory, transport), SETTINGS, -34, -58, 10, 28)
        again = pvgis.fetch(CachedSource(self.directory, OfflineTransport()), SETTINGS, -34, -58, 10, 28)
        self.assertEqual((first, len(transport.requests)), (again, 1))

    def test_a_new_plane_is_a_new_request(self):
        transport = ReplayTransport()
        source = CachedSource(self.directory, transport)
        for tilt in (10, 30):
            pvgis.fetch(source, SETTINGS, -34, -58, tilt, 28)
        self.assertEqual(len(transport.requests), 2)

    def test_offline_without_cache_fails_clearly(self):
        with self.assertRaisesRegex(DataSourceError, "offline"):
            pvgis.fetch(CachedSource(self.directory, OfflineTransport()), SETTINGS, -34, -58, 10, 28)

    def test_unexpected_answer_is_rejected(self):
        class Broken:
            def get_json(self, url):
                return {}

        with self.assertRaisesRegex(DataSourceError, "unexpected"):
            pvgis.fetch(CachedSource(self.directory, Broken()), SETTINGS, -34, -58, 10, 28)


if __name__ == "__main__":
    unittest.main()
