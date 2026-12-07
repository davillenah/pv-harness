"""Adapter: study -> calculation record."""


def build(parameters, study):
    found = dict(earthing_system=parameters.earthing_system, family=study.family, rcd_ma=parameters.rcd_ma,
                 touch_voltage_v=parameters.touch_voltage_v, max_earth_resistance_ohm=study.max_earth_resistance_ohm)
    if not study.resistance_limit:
        del found["max_earth_resistance_ohm"]  # the criterion belongs to TT only
    return found
