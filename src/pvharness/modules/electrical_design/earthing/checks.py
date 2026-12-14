"""Open matters of the earthing: arrangements without a calculated limit and stricter requirements."""
from pvharness.core import language
from pvharness.core.formatting import compact
from pvharness.modules.electrical_design.earthing import families

MESSAGES = {
    "es": dict(
        required="Se exige una resistencia de puesta a tierra no mayor que {required} Ω, más estricta que el límite "
                 "eléctrico que muestra esta memoria.",
        earthing="La protección contra contactos indirectos del esquema {system} no se calcula; no se publica un límite "
                 "de resistencia de tierra.",
        supply_earth="El esquema declarado es TT, pero las masas se vinculan a la puesta a tierra del neutro de la "
                     "alimentación: con esa vinculación el esquema es TN (IEC 60364-1, 312.2). Se debe definir el "
                     "esquema real con el relevamiento; el límite de resistencia de tierra no es válido hasta entonces."),
    "en": dict(
        required="An earth resistance of no more than {required} Ω is required, stricter than the electrical limit "
                 "this report shows.",
        earthing="The protection against indirect contact of the {system} arrangement is not calculated; no earth "
                 "resistance limit is published.",
        supply_earth="The declared arrangement is TT, but the masses join the earth of the supply neutral: with that "
                     "bond the arrangement is TN (IEC 60364-1, 312.2). The real arrangement is to be defined with the "
                     "survey; the earth resistance limit is not valid until then."),
}


def _earthing(parameters):
    system = getattr(parameters, "earthing_system", "TT")
    return None if families.family(system) == "TT" else MESSAGES[language.current()]["earthing"].format(system=system)


def _required(parameters):
    required = getattr(parameters, "required_earth_ohm", None)
    if required is None or required >= parameters.touch_voltage_v / (parameters.rcd_ma / 1000):
        return None
    return MESSAGES[language.current()]["required"].format(required=compact(required))


def _supply_earth(parameters):
    """TT needs an earth of the masses independent of the supply's; bonded to it, the arrangement is TN."""
    bonded = getattr(parameters, "masses_on_supply_earth", None)
    if not bonded or families.family(getattr(parameters, "earthing_system", "TT")) != "TT":
        return None
    return MESSAGES[language.current()]["supply_earth"]


def open_matters(parameters):
    return [matter for matter in (_required(parameters), _earthing(parameters), _supply_earth(parameters)) if matter]
