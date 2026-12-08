"""Cache of derived results that depend only on declared inputs and can always be regenerated.

A result is stored under a name and a fingerprint of its inputs and of the harness code, so a change of either
gives a new file and the stale one is deleted: invalidation is automatic and nothing here is ever authoritative.
A file that cannot be read is calculated again.
"""
from pathlib import Path

import numpy as np

from pvharness.core import fingerprint


class DerivedCache:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.hits = 0
        self.misses = 0

    def _path(self, name, inputs):
        return self.directory / f"{name}-{fingerprint.of(name=name, inputs=inputs, code=fingerprint.code_version())[:20]}.npz"

    def arrays(self, name, inputs, compute):
        """The arrays of ``compute()`` (a mapping of text to numpy arrays) for these inputs, stored for next time."""
        path = self._path(name, inputs)
        if path.is_file():
            try:
                with np.load(path) as stored:
                    found = {key: stored[key] for key in stored.files}
                self.hits += 1
                return found
            except (OSError, ValueError):
                path.unlink(missing_ok=True)
        self.misses += 1
        result = {key: np.asarray(value) for key, value in compute().items()}
        self.directory.mkdir(parents=True, exist_ok=True)
        for stale in self.directory.glob(f"{name}-*.npz"):
            stale.unlink(missing_ok=True)
        np.savez_compressed(path, **result)
        return result
