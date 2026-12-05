"""Presenter: wind study -> text of every template marker."""
from pvharness.core.formatting import compact, latex, grouped, number, table_row
from pvharness.modules.wind_action.parameters import ZONES


class Presenter:
    def __init__(self, parameters, inputs, study, admissible):
        self.p = parameters
        self.inputs = inputs
        self.array = inputs.array
        self.s = study
        self.text = parameters.text
        self.admissible = admissible

    def markers(self):
        values = self._inputs()
        values.update(self._pressures())
        values.update(self._resultants())
        values.update(self._verification())
        values.update(self._tables())
        values.update(self.text["site"])
        return values

    def _inputs(self):
        p, a, c = self.p, self.array, self.p.climate
        return {
            "STRUCTURE_LENGTH": compact(self.inputs.length_m), "STRUCTURE_WIDTH": compact(self.inputs.width_m),
            "HALF_STRUCTURE_WIDTH": number(self.inputs.width_m / 2),
            "STRUCTURE_HEIGHT": compact(p.structure_height_m),
            "MEAN_HEIGHT": number(p.structure_height_m + p.module_rise_m, 1), "TILT": compact(a.tilt),
            "AZIMUTH": compact(self.inputs.azimuth), "MODULE_COUNT": str(a.module_count),
            "ORIENTATION_DETAIL": self.text["orientation"][self.inputs.configuration].format(
                chord=number(a.chord_m, 3)),
            "CHORD": number(a.chord_m, 3), "PROJECTED_WIDTH": number(a.projected_width_m, 3),
            "OVERHANG": number(self.inputs.overhang_m), "TOTAL_AREA": number(a.total_area_m2, 1),
            "TOTAL_AREA_ROUNDED": grouped(a.total_area_m2), "MODULE_MODEL": self.inputs.model,
            "MODULE_WEIGHT": number(a.module_weight_kg, 1), "BASIC_SPEED": number(c.speed_m_s, 1),
            "BASIC_SPEED_SHORT": compact(c.speed_m_s), "EXPOSURE": p.exposure.adopted,
            "TOPOGRAPHY_FACTOR": number(c.topography), "DIRECTIONALITY_FACTOR": number(c.directionality),
            "RISK_CATEGORY": c.risk_category, "ALTITUDE": compact(c.ground_altitude_m),
            "ALTITUDE_FACTOR": number(self.s.ke, 3), "GUST_FACTOR": number(c.gust),
            "SERVICE_DIVISOR": number(c.service_divisor, 1),
        }

    def _pressures(self):
        s, zones, v = self.s, self.s.zones, self.s.validity
        low, high = self.p.limits.height_ratio
        key = "inside" if v.inside else "accepted" if v.accepted else "outside"
        return {
            "KZ": number(s.kz, 3), "QH": number(s.qh_n_m2, 0), "QH_KPA": number(s.qh_n_m2 / 1000, 3),
            "QH_KPA_SHORT": number(s.qh_n_m2 / 1000), "QH_G": number(s.qh_n_m2 * self.p.climate.gust / 1000, 3),
            "SUCTION_EDGE": number(-zones["B"].envelope_kpa), "SUCTION_INTERIOR": number(-zones["A"].envelope_kpa),
            "SUCTION_FASTENER": number(-zones["C"].envelope_kpa),
            "SUCTION_GLOBAL": number(-zones["G"].envelope_kpa), "PRESSURE_EDGE": number(zones["B"].down_kpa),
            "HEIGHT_RATIO": number(v.height_ratio), "RATIO_LOW": number(low), "RATIO_HIGH": number(high, 1),
            "ZONE_WIDTH": number(v.zone_width_m),
            "RANGE_NOTE": self.text["range"][key].format(ratio=number(v.height_ratio),
                                                         acceptance=self.p.limits.acceptance),
        }

    def _resultants(self):
        s, f = self.s, self.p.fixing
        strength = self.p.climate.service_divisor
        case, windward, leeward = s.moment_case
        return {
            "DOWN_KN_W": grouped(s.downforce_kn * strength), "UPLIFT_KN_W": grouped(s.uplift_kn * strength),
            "UPLIFT_OPEN_KN_W": grouped(s.uplift_open_kn * strength),
            "HORIZONTAL_KN_W": grouped(s.horizontal_kn * strength), "FRICTION_KN_W": grouped(s.friction_kn * strength),
            "OVERTURNING_W": number(s.overturning_knm_m * strength),
            "MINIMUM_KN": grouped(s.minimum_horizontal_kn), "MINIMUM_KN_W": grouped(s.minimum_horizontal_kn * strength),
            "MOMENT_CASE": self.text["cases"].get(case, case), "CN_WINDWARD": number(windward),
            "CN_LEEWARD": number(leeward), "FRICTION_SURFACES": str(f.friction_surfaces),
            "DEAD_KPA": number(s.dead_load_kpa), "DEAD_KN": grouped(s.dead_load_kn),
            "DEAD_LINE": number(s.dead_load_kpa * self.array.chord_m), "DOWN_KN": grouped(s.downforce_kn),
            "DOWN_LINE": number(s.line_down), "UPLIFT_KN": grouped(s.uplift_kn),
            "UPLIFT_LINE": number(s.line_uplift), "UPLIFT_OPEN_KN": grouped(s.uplift_open_kn),
            "HORIZONTAL_KN": grouped(s.horizontal_kn), "FRICTION_KN": grouped(s.friction_kn),
            "FRICTION_COEF": latex(number(f.friction_coefficient)), "ECCENTRICITY": number(s.eccentricity_m),
            "OVERTURNING": number(s.overturning_knm_m),
            "TRIBUTARY": number(self.array.chord_m / f.rails_per_row, 3),
            "CONTINUITY": number(f.continuity_factor, 1),
            "RAIL_INSET": number(self.array.chord_m / 4),
            "RAIL_HALF_SPACING": number(self.array.projected_width_m / 4),
            "SAFETY_FACTOR": number(f.safety_factor, 1),
        }

    def _result(self, ok):
        return self.text["result"]["unknown" if ok is None else "ok" if ok else "fail"]

    def _verification(self):
        c, zones = self.s.capacity, self.s.zones
        design = lambda value: "-" if value is None else number(value)
        load = lambda value: "-" if value is None else grouped(value)
        edge = c.suction_by_zone["B"]
        key = "unknown" if c.rear_kpa is None else "ok" if c.all_ok else "fail"
        fields = dict(edge=number(edge), rear=design(c.rear_kpa), required=number(edge * self.p.fixing.safety_factor, 1))
        rows = [(self.text["check"]["down"], self.s.capacity.down_max_kpa, c.front_kpa, c.front_ok),
                (self.text["check"]["interior"], c.suction_by_zone["A"], c.rear_kpa, c.interior_ok),
                (self.text["check"]["edge"], edge, c.rear_kpa, c.edge_ok)]
        return {
            "REAR_TEST_PA": load(self.array.rear_test_load_pa), "FRONT_TEST_PA": load(self.array.front_test_load_pa),
            "REAR_DESIGN_PA": load(None if c.rear_kpa is None else c.rear_kpa * 1000),
            "FRONT_DESIGN_PA": load(None if c.front_kpa is None else c.front_kpa * 1000),
            "ROWS_CHECK": "\n".join(table_row(label, number(value), design(limit), self._result(ok))
                                    for label, value, limit, ok in rows),
            "VERDICT_TEXT": self.text["verdict"][key].format(**fields),
            "CONCLUSION_TEXT": self.text["conclusion"][key].format(**fields),
            "TILT_DECISION": self._decision(),
        }

    def _decision(self):
        if self.admissible is None:
            return self.text["tilt"]["no_limit"].format(tilt=compact(self.array.tilt))
        if not self.admissible:
            return self.text["tilt"]["none"].format(tilt=compact(self.array.tilt))
        return self.text["tilt"]["admissible"].format(
            tilt=compact(self.array.tilt), list=", ".join(compact(t) + "°" for t in self.admissible),
            limit=compact(self.p.max_structure_uplift_kn))

    def _tables(self):
        s = self.s
        zone_rows = [table_row(self.text["zones"][k], number(s.zones[k].cmax, 1), number(s.zones[k].cmin0, 1),
                               number(s.zones[k].cmin1, 1), number(s.zones[k].down_kpa),
                               number(s.zones[k].envelope_kpa)) for k in ZONES]
        strength = self.p.climate.service_divisor
        keys = ("interior_up", "borde_up", "interior_dw", "borde_dw")
        reaction_rows = [table_row(number(r["s"]), *(number(r[k] * strength, 1) for k in keys))
                         for r in s.reactions]
        tilt_rows = [table_row(compact(r["theta"]), number(r["glob_up"]), number(r["glob_dw"]), number(r["loc_up"]),
                               number(r["loc_dw"])) for r in s.sensitivity]
        exposure_rows = [table_row(self.text["exposures"].get(k, k), number(v / 1000, 3))
                         for k, v in s.exposure_q.items()]
        return {"ROWS_ZONES": "\n".join(zone_rows), "ROWS_REACTIONS": "\n".join(reaction_rows),
                "ROWS_TILT": "\n".join(tilt_rows), "ROWS_EXPOSURE": "\n".join(exposure_rows)}
