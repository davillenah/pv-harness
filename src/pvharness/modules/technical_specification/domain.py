"""What the tender must require and what has to be solved before issuing it. Pure functions."""
from dataclasses import dataclass

NO_WIND, MODULE_WIND, SHORT_CIRCUIT, EARTH, TERMS, LISTS = "no_wind", "module_wind", "short_circuit", "earth", "terms", "lists"
NO_LISTS, COMPLIANCE, NO_COMPLIANCE = "no_lists", "compliance", "no_compliance"
DRAFT, ISSUABLE = "draft", "issuable"


@dataclass(frozen=True)
class Design:
    module_capacity_ok: object  # None: the wind action was not studied
    tt_earth_ohm: object  # None: the arrangement has no electrode resistance limit (not TT)
    pending_list_items: object  # None: the lists were not produced
    open_requirements: object  # None: compliance was not studied
    wind_handed_over: bool = False  # the structural engineer defines the wind loads with the data sheet FV-HD-01


@dataclass(frozen=True)
class Study:
    earth_limit_ohm: object  # None: no limit applies, the loop impedance is the criterion
    owner_governs: bool
    undefined_terms: int
    open_conditions: tuple

    @property
    def issue_state(self):
        return DRAFT if self.open_conditions else ISSUABLE


def earth_limit(tt_ohm, owner_ohm):
    """The stricter of the electrical limit of the earthing arrangement and the owner requirement.

    Without a limit of the arrangement the owner requirement, if any, is the only one."""
    if tt_ohm is None:
        return owner_ohm, owner_ohm is not None
    if owner_ohm is not None and owner_ohm < tt_ohm:
        return owner_ohm, True
    return tt_ohm, False


def run(parameters, design):
    limit, owner_governs = earth_limit(design.tt_earth_ohm, parameters.owner_earth_ohm)
    undefined = sum(value is None for value in parameters.terms.values())
    conditions = (
        (NO_WIND, design.module_capacity_ok is None and not design.wind_handed_over),
        (MODULE_WIND, design.module_capacity_ok is not None and not design.module_capacity_ok),
        (SHORT_CIRCUIT, not parameters.short_circuit_confirmed),
        (EARTH, owner_governs and not parameters.owner_earth_confirmed),
        (TERMS, undefined > 0),
        (NO_LISTS, design.pending_list_items is None),
        (LISTS, bool(design.pending_list_items)),
        (NO_COMPLIANCE, design.open_requirements is None),
        (COMPLIANCE, bool(design.open_requirements)))
    return Study(limit, owner_governs, undefined, tuple(key for key, is_open in conditions if is_open))
