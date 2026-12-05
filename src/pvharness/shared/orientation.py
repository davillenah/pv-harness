"""Strategy: how a module is oriented on a long, narrow structure.

A new orientation is added by writing a subclass and listing it in ORIENTATIONS.
"""
from abc import ABC, abstractmethod


class Orientation(ABC):
    name = ""

    @abstractmethod
    def sides(self, candidate):
        """Return (side along the structure, side across the structure), metres."""


class Portrait(Orientation):
    """Long side across the structure."""

    name = "Portrait"

    def sides(self, candidate):
        return candidate.width_m, candidate.length_m


class Landscape(Orientation):
    """Long side along the structure."""

    name = "Landscape"

    def sides(self, candidate):
        return candidate.length_m, candidate.width_m


ORIENTATIONS = (Portrait(), Landscape())
