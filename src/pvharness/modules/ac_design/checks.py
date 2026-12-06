"""Open matters of the supply: fault current and voltage range of the main load."""
from pvharness.core import language
from pvharness.core.formatting import compact, number
from pvharness.modules.ac_design import domain

MESSAGES = {
    "es": dict(
        fault="La cota de la corriente de cortocircuito calculada con los transformadores de alimentación es de "
              "{bound} kA y supera los {assumed} kA adoptados: deben verificarse los poderes de corte.",
        fault_phases="No hay método para estimar el cortocircuito con los transformadores declarados en una "
                     "instalación que no es trifásica.",
        voltage="La tensión nominal del sitio ({site} V) está fuera del rango de alimentación de la carga "
                "({low} a {high} V)."),
    "en": dict(
        fault="The bound of the short-circuit current from the supply transformers is {bound} kA, above "
              "the {assumed} kA adopted: breaking capacities must be verified.",
        fault_phases="There is no method to estimate the fault current from the declared transformers in an "
                     "installation that is not three phase.",
        voltage="The nominal site voltage ({site} V) is outside the supply range of the load ({low} to {high} V)."),
}


def _fault(parameters, source):
    if not parameters.supply_transformers:
        return None
    if source.phases != 3:
        return MESSAGES[language.current()]["fault_phases"]
    bound = domain.fault_bound_ka(parameters.supply_transformers, source.line_voltage_v, parameters.supply_cable)
    assumed = parameters.protection.short_circuit_ka
    if bound <= assumed:
        return None
    return MESSAGES[language.current()]["fault"].format(bound=number(bound, 1), assumed=compact(assumed))


def _voltage(parameters, load):
    limits = load.get("voltage_range_v")
    site = parameters.nominal_voltage_v
    if not limits or limits[0] <= site <= limits[1]:
        return None
    return MESSAGES[language.current()]["voltage"].format(site=compact(site), low=compact(limits[0]),
                                                          high=compact(limits[1]))


def open_matters(parameters, context):
    found = (_fault(parameters, context.source), _voltage(parameters, context.load))
    return [matter for matter in found if matter]
