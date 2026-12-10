"""Open matters of the earthing: arrangements without a calculated limit and stricter requirements."""
from pvharness.core import language
from pvharness.core.formatting import compact
from pvharness.modules.electrical_design.earthing import families

MESSAGES = {
    "es": dict(
        required="Se exige una resistencia de puesta a tierra no mayor que {required} Ω, más estricta que el límite "
                 "eléctrico que muestra esta memoria.",
        earthing="La protección contra contactos indirectos del esquema {system} no se calcula; no se publica un límite "
                 "de resistencia de tierra."),
    "en": dict(
        required="An earth resistance of no more than {required} Ω is required, stricter than the electrical limit "
                 "this report shows.",
        earthing="The protection against indirect contact of the {system} arrangement is not calculated; no earth "
                 "resistance limit is published."),
}


def _earthing(parameters):
    system = getattr(parameters, "earthing_system", "TT")
    return None if families.family(system) == "TT" else MESSAGES[language.current()]["earthing"].format(system=system)


def _required(parameters):
    required = getattr(parameters, "required_earth_ohm", None)
    if required is None or required >= parameters.touch_voltage_v / (parameters.rcd_ma / 1000):
        return None
    return MESSAGES[language.current()]["required"].format(required=compact(required))


def open_matters(parameters):
    return [matter for matter in (_required(parameters), _earthing(parameters)) if matter]
