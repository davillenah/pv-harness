"""Open matters of the supply: fault current and voltage range of the main load."""
from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.modules.ac_design import domain
from pvharness.shared import export_limit

MESSAGES = {
    "es": dict(
        above="La estimación supera además los {assumed} kA adoptados: deben verificarse los poderes de corte.",
        ct_export="Como la instalación puede entregar energía a la red, los transformadores de corriente se dimensionan "
                  "con la mayor entre la corriente de la carga y la de los inversores ({current} A).",
        factors="La corriente de cortocircuito estimada ({bound} kA) usa la tensión nominal y la impedancia nominal: "
                "no es una cota mientras no se declaren el factor de tensión y la tolerancia de impedancia.",
        fault="La cota de la corriente de cortocircuito calculada con los transformadores de alimentación es de "
              "{bound} kA y supera los {assumed} kA adoptados: deben verificarse los poderes de corte.",
        fault_phases="No hay método para estimar el cortocircuito con los transformadores declarados en una "
                     "instalación que no es trifásica.",
        voltage="La tensión nominal del sitio ({site} V) está fuera del rango de alimentación de la carga "
                "({low} a {high} V)."),
    "en": dict(
        above="The estimate is also above the {assumed} kA adopted: breaking capacities must be verified.",
        ct_export="As the installation may deliver energy to the grid, the current transformers are sized for the larger "
                  "of the load current and the inverter current ({current} A).",
        factors="The estimated fault current ({bound} kA) uses nominal voltage and nominal impedance: it is not a bound "
                "until the voltage factor and the impedance tolerance are declared.",
        fault="The bound of the short-circuit current from the supply transformers is {bound} kA, above "
              "the {assumed} kA adopted: breaking capacities must be verified.",
        fault_phases="There is no method to estimate the fault current from the declared transformers in an "
                     "installation that is not three phase.",
        voltage="The nominal site voltage ({site} V) is outside the supply range of the load ({low} to {high} V)."),
}


def export_metering(source, load_current_a):
    """Sentence added to the metering text when the transformer must also carry the exported current."""
    if not source.export:
        return ""
    current = max(source.units * source.iac_max_a, load_current_a)
    return " " + MESSAGES[language.current()]["ct_export"].format(current=number(current, 0))


def _fault(parameters, source):
    if not parameters.supply_transformers:
        return None
    if source.phases != 3:
        return MESSAGES[language.current()]["fault_phases"]
    factor, tolerance = parameters.fault_voltage_factor, parameters.impedance_tolerance_pct
    declared = factor is not None and tolerance is not None
    bound = domain.fault_bound_ka(parameters.supply_transformers, source.line_voltage_v, parameters.supply_cable,
                                  factor if declared else 1.0, tolerance if declared else 0.0)
    assumed = parameters.protection.short_circuit_ka
    found = [] if declared else [MESSAGES[language.current()]["factors"].format(bound=number(bound, 1))]
    if bound > assumed:
        found.append(MESSAGES[language.current()]["fault" if declared else "above"].format(
            bound=number(bound, 1), assumed=compact(assumed)))
    return " ".join(found) or None


def _voltage(parameters, load):
    limits = load.get("voltage_range_v")
    site = parameters.nominal_voltage_v
    if not limits or limits[0] <= site <= limits[1]:
        return None
    return MESSAGES[language.current()]["voltage"].format(site=compact(site), low=compact(limits[0]),
                                                          high=compact(limits[1]))


def open_matters(parameters, context):
    found = (_fault(parameters, context.source), _voltage(parameters, context.load))
    found += (export_limit.open_matter(context.connection, context.grid),
              export_limit.controller_open_matter(context.connection))
    return [matter for matter in found if matter]
