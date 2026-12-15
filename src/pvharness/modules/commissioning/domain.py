"""Pure calculation of the commissioning protocol: expected string values and the insulation test.

The open-circuit voltage is corrected for the cell temperature only; its small change with irradiance is left to the
tolerance. The short-circuit current is scaled with irradiance and corrected for the cell temperature.
"""
from dataclasses import dataclass

STC_IRRADIANCE = 1000.0
STC_TEMPERATURE = 25.0


@dataclass(frozen=True)
class StringTest:
    string: str
    inverter: int
    mppt: int
    modules: int
    voc_stc_v: float
    voc_ref_v: float
    voc_low_v: float
    voc_high_v: float
    isc_ref_a: float
    isc_low_a: float
    isc_high_a: float


@dataclass(frozen=True)
class Study:
    strings: tuple
    system_voltage_v: float
    insulation: object  # the InsulationRow that applies, or None when no row covers the system voltage


def expected_voc(series, voc_v, coefficient_pct, cell_c):
    return series * voc_v * (1 + coefficient_pct / 100 * (cell_c - STC_TEMPERATURE))


def expected_isc(isc_a, coefficient_pct, irradiance, cell_c):
    return isc_a * irradiance / STC_IRRADIANCE * (1 + coefficient_pct / 100 * (cell_c - STC_TEMPERATURE))


def band(value, pct):
    return value * (1 - pct / 100), value * (1 + pct / 100)


def string_test(item, sheet, p):
    series, ref, tol = len(item["modules"]), p.reference, p.tolerance
    voc = expected_voc(series, sheet["voc_v"], sheet["g_voc_pct"], ref.cell_temperature_c)
    isc = expected_isc(sheet["isc_a"], sheet["g_isc_pct"], ref.irradiance_wm2, ref.cell_temperature_c)
    return StringTest(item["string"], item["inverter"], item["mppt"], series, series * sheet["voc_v"], voc,
                      *band(voc, tol.voc_pct), isc, *band(isc, tol.isc_pct))


def system_voltage(insulation, strings, voc_cold_max):
    if insulation.basis == "voc_cold_max":
        return float(voc_cold_max)
    return insulation.factor * max(s.voc_stc_v for s in strings)


def insulation_row(rows, voltage):
    return next((row for row in rows if voltage <= row.up_to_v), None)


def run(p, sheet, strings, voc_cold_max):
    tests = tuple(string_test(item, sheet, p) for item in strings)
    voltage = system_voltage(p.insulation, tests, voc_cold_max)
    return Study(tests, voltage, insulation_row(p.insulation.rows, voltage))
