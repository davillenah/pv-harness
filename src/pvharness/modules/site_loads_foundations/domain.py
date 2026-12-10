"""Pure checks of the site loads and foundations.

Each check compares declared values and nothing else: a value it needs and does not have is listed in ``missing`` and
the check stays open. No limit, factor or threshold is defined here; every one comes from the inputs or from the
design basis.
"""
from dataclasses import dataclass, field

PASS, FAIL, OPEN = "pass", "fail", "open"
BY_WIND = "by_wind"  # compared, foundation by foundation, with the support actions of the ground wind study
RIGID, FLEXIBLE = "rigid", "flexible"


@dataclass(frozen=True)
class Check:
    status: str
    missing: tuple = ()
    values: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Study:
    snow: Check
    corrosion: Check
    foundation: Check
    water: Check
    dynamic: Check


def _number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _verdict(missing, passes):
    return OPEN if missing else (PASS if passes else FAIL)


def snow(declared, front_test_pa, safety_factor):
    """Design snow load against the front test load of the adopted module, reduced by the load safety factor."""
    front = _number(front_test_pa)
    missing = tuple(name for name, found in (("snow.design_load", declared), ("module.front_test_load", front))
                    if found is None)
    if missing:
        return Check(OPEN, missing, {"load_pa": declared.load_pa if declared else None, "test_pa": front})
    capacity = front / safety_factor
    return Check(_verdict((), declared.load_pa <= capacity), (),
                 dict(load_pa=declared.load_pa, test_pa=front, factor=safety_factor, capacity_pa=capacity,
                      utilisation=declared.load_pa / capacity if capacity else None))


def corrosion(declared):
    """The declared category and materials are stated; no stored table pairs them, so the pairing stays open."""
    missing = () if declared else ("corrosion.category", "corrosion.materials")
    values = dict(category=declared.category, parts=[(m.part, m.material) for m in declared.materials]) \
        if declared else {}
    return Check(OPEN, (*missing, "corrosion.compatibility_table"), values)


def _action(test_kn, total_kn, installed, factor, names):
    """One action on one zone: the factored share of every foundation against its test result."""
    missing = tuple(name for name, found in zip(names, (test_kn, total_kn, factor)) if found is None)
    if missing:
        return dict(status=OPEN, missing=missing, test_kn=test_kn, demand_kn=None)
    demand = factor * total_kn / installed
    return dict(status=PASS if demand <= test_kn else FAIL, missing=(), test_kn=test_kn, demand_kn=demand)


def _zone(zone, uplift_kn, lateral_kn, installed, factor):
    tension = _action(zone.tension_test_kn, uplift_kn, installed, factor,
                      ("foundation.tension_test", "foundation.design_uplift", "foundation.action_factor"))
    lateral = _action(zone.lateral_test_kn, lateral_kn, installed, factor,
                      ("foundation.lateral_test", "foundation.design_lateral", "foundation.action_factor"))
    return dict(name=zone.name, installed=zone.installed, tested=zone.tested, tension=tension, lateral=lateral)


def _by_wind(test_kn, name):
    """A test left to the ground wind study, which compares it with the action on one foundation."""
    return dict(status=BY_WIND, missing=() if test_kn is not None else (name,), test_kn=test_kn, demand_kn=None)


def foundation(declared, wind_uplift_kn=None, ground=False):
    """Tension and lateral test results of every zone against the design actions shared by the foundations.

    On the ground, without declared actions, each test is compared with the support actions of the ground wind study.
    """
    if declared is None:
        return Check(OPEN, ("foundation.tests", "foundation.required_test_count"))
    uplift = declared.uplift_kn if declared.uplift_kn is not None else _number(wind_uplift_kn)
    installed = sum(z.installed for z in declared.zones)
    by_wind = ground and uplift is None and declared.lateral_kn is None
    if by_wind:
        zones = [dict(name=z.name, installed=z.installed, tested=z.tested,
                      tension=_by_wind(z.tension_test_kn, "foundation.tension_test"),
                      lateral=_by_wind(z.lateral_test_kn, "foundation.lateral_test")) for z in declared.zones]
    else:
        zones = [_zone(z, uplift, declared.lateral_kn, installed, declared.factor) for z in declared.zones]
    missing = {name for z in zones for key in ("tension", "lateral") for name in z[key]["missing"]}
    missing |= {"foundation.tests_performed"} if any(z["tested"] == 0 for z in zones) else set()
    missing |= {"foundation.required_test_count"}  # no stored standard gives the number of tests required
    failed = any(z[key]["status"] == FAIL for z in zones for key in ("tension", "lateral"))
    return Check(FAIL if failed else OPEN, tuple(sorted(missing)),
                 dict(kind=declared.kind, zones=zones, uplift_kn=uplift, lateral_kn=declared.lateral_kn,
                      factor=declared.factor, installed=installed, by_wind=by_wind))


def water(declared):
    """The lowest live part against the declared flood level plus the required clearance."""
    if declared is None:
        return Check(OPEN, ("water.drainage", "water.flood_level"))
    needed = (("water.flood_level", declared.flood_level_m), ("water.live_height", declared.live_height_m),
              ("water.freeboard", declared.freeboard_m))
    missing = tuple(name for name, found in needed if found is None)
    clearance = None if missing else declared.live_height_m - declared.flood_level_m
    return Check(_verdict(missing, clearance is not None and clearance >= (declared.freeboard_m or 0)), missing,
                 dict(flood_level_m=declared.flood_level_m, live_height_m=declared.live_height_m,
                      freeboard_m=declared.freeboard_m, clearance_m=clearance))


def dynamic(declared):
    """Rigid or flexible by the declared threshold. A flexible structure needs a dynamic analysis that is not done here."""
    frequency = declared.frequency_hz if declared else None
    threshold = declared.threshold_hz if declared else None
    missing = tuple(name for name, found in (("dynamic.frequency", frequency), ("dynamic.threshold", threshold))
                    if found is None)
    values = dict(frequency_hz=frequency, threshold_hz=threshold,
                  response=(declared.response_name, declared.response_value) if declared and declared.response_value
                  is not None else None)
    if missing:
        return Check(OPEN, missing, values)
    flexible = frequency < threshold
    return Check(OPEN if flexible else PASS, ("dynamic.response_verification",) if flexible else (),
                 dict(values, behaviour=FLEXIBLE if flexible else RIGID))


def run(parameters, front_test_pa, safety_factor, wind_uplift_kn=None, ground=False):
    return Study(snow(parameters.snow, front_test_pa, safety_factor), corrosion(parameters.corrosion),
                 foundation(parameters.foundation, wind_uplift_kn, ground), water(parameters.water),
                 dynamic(parameters.dynamic))
