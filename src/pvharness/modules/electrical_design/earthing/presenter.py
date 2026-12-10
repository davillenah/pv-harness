"""Texts of the report."""
import math

from pvharness.core import language
from pvharness.core.formatting import compact
from pvharness.modules.electrical_design.earthing import families


class Presenter:
    WORDS = {"es": " (tipo declarado en la hoja de datos del inversor: {type})",
             "en": " (type declared in the data sheet of the inverter: {type})"}

    def __init__(self, parameters, units, study, dc_rcd_type=None):
        self.p, self.units, self.study = parameters, units, study
        self.dc_rcd_type = dc_rcd_type

    def _dc_rcd(self):
        """The type of the DC residual current device as the data sheet of the inverter declares it, or nothing."""
        if not self.dc_rcd_type:
            return ""
        return self.WORDS[language.current()].format(type=self.dc_rcd_type)

    def markers(self):
        p, study = self.p, self.study
        values = {
            "EARTHING": p.earthing_system, "RCD_MA": compact(p.rcd_ma), "RCD_A": compact(p.rcd_ma / 1000),
            "TOUCH_V": compact(p.touch_voltage_v), "UNITS": str(self.units), "DC_RCD": self._dc_rcd(),
            "RA_MAX": str(math.floor(study.max_earth_resistance_ohm)) if study.resistance_limit else "–",
        }
        return {**values, **families.markers(p.earthing_system, values)}
