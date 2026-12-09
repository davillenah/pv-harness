"""`handoff` with a profile that does not exist says which ones do."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from pvharness import cli
from pvharness.core.storage import write_json


class HandoffCommandTest(unittest.TestCase):
    def test_an_unknown_profile_names_the_ones_there_are(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "p"
            write_json(directory / ".pvharness" / "project.json", {"id": "p", "discipline": "photovoltaic", "modules": []})
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = cli.main(["handoff", str(directory), "--profile", "no-such-profile"])
        self.assertEqual(code, 1)
        self.assertIn("no-such-profile", err.getvalue())
        self.assertIn("available: ", err.getvalue())
        self.assertIn("cad-bim", err.getvalue())


if __name__ == "__main__":
    unittest.main()
