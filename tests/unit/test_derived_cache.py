import tempfile
import unittest
from pathlib import Path

import numpy as np

from pvharness.core.derived_cache import DerivedCache
from pvharness.modules.shading_wallace import sky


class DerivedCacheTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cache = DerivedCache(Path(self.temp.name) / "derived")
        self.calls = 0

    def tearDown(self):
        self.temp.cleanup()

    def compute(self, scale=1.0):
        def run():
            self.calls += 1
            return {"values": np.arange(4) * scale}
        return run

    def test_the_second_request_with_the_same_inputs_is_read_not_calculated(self):
        first = self.cache.arrays("series", {"a": 1}, self.compute())
        second = self.cache.arrays("series", {"a": 1}, self.compute())
        self.assertEqual(self.calls, 1)
        self.assertEqual((self.cache.hits, self.cache.misses), (1, 1))
        np.testing.assert_array_equal(first["values"], second["values"])

    def test_changed_inputs_calculate_again_and_the_stale_file_is_removed(self):
        self.cache.arrays("series", {"a": 1}, self.compute())
        self.cache.arrays("series", {"a": 2}, self.compute(2.0))
        self.assertEqual(self.calls, 2)
        self.assertEqual(len(list(self.cache.directory.glob("series-*.npz"))), 1)

    def test_a_damaged_file_is_calculated_again(self):
        self.cache.arrays("series", {"a": 1}, self.compute())
        next(self.cache.directory.glob("series-*.npz")).write_bytes(b"not an archive")
        again = self.cache.arrays("series", {"a": 1}, self.compute())
        self.assertEqual(self.calls, 2)
        np.testing.assert_array_equal(again["values"], np.arange(4))

    def test_the_sky_survives_a_round_trip_through_the_cache(self):
        declinations = (-20.0, -10.0, 0.0, 10.0, 20.0)
        built = sky.Sky(-12.0, declinations)
        stored = sky.Sky.from_arrays(self.cache.arrays("sky", {"l": -12.0}, built.to_arrays))
        read = sky.Sky.from_arrays(self.cache.arrays("sky", {"l": -12.0}, built.to_arrays))
        self.assertEqual(self.cache.hits, 1)
        profile = np.full(len(sky.AZIMUTHS), 20.0)
        table = type("T", (), {"columns": {c: (1.0,) * sky.BANDS for c in range(1, sky.COLUMNS + 1)}})()
        self.assertEqual(built.loss(profile, table), stored.loss(profile, table))
        self.assertEqual(built.loss(profile, table), read.loss(profile, table))


if __name__ == "__main__":
    unittest.main()
