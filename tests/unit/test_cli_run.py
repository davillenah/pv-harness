"""CHG-181: the ``run`` command works through the command line; a second ``_show`` once replaced the one ``run`` prints with."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from pvharness.cli import main


class RunThroughTheCommandLineTest(unittest.TestCase):
    def test_run_prints_the_result_and_the_build_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            hidden = Path(folder) / "project" / ".pvharness"
            hidden.mkdir(parents=True)
            (hidden / "project.json").write_text(json.dumps(
                {"id": "run-by-cli", "discipline": "photovoltaic", "modules": [], "publish": {}}), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["run", str(Path(folder) / "project"), "--offline", "--no-figures"])
            self.assertEqual(0, code)
            self.assertIn("Build directory:", out.getvalue())


if __name__ == "__main__":
    unittest.main()
