"""Protection against indirect contact of the earthing arrangement. Pure functions."""
from dataclasses import dataclass

from pvharness.modules.electrical_design.earthing.families import family


@dataclass(frozen=True)
class Study:
    family: str
    max_earth_resistance_ohm: float  # R_A <= U_L / I_dn, the criterion of the TT arrangement only

    @property
    def resistance_limit(self):
        return self.family == "TT"


def run(parameters):
    return Study(family(parameters.earthing_system), parameters.touch_voltage_v / (parameters.rcd_ma / 1000))
