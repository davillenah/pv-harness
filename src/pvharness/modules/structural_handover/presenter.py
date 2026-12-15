"""Texts of the structural data sheet. Project wording comes from the inputs; the few words below follow the
language of the run."""
from pvharness.core import language
from pvharness.core.formatting import bold, compact, grouped, number, table_row

WORDS = {
    "es": dict(portrait="vertical (*portrait*)", landscape="horizontal (*landscape*)", none="Sin consultas abiertas.",
               no_remarks="Sin observaciones.", headers_closed=("Dato", "Valor", "Fuente"),
               headers_assumed=("Supuesto", "Valor adoptado", "Origen"),
               inverters="| Inversores | {n} × {model}, de {each} kg cada uno, {total} kg en total | FV-MC-02 |"),
    "en": dict(portrait="upright (portrait)", landscape="lying (landscape)", none="No open questions.",
               no_remarks="No remarks.", headers_closed=("Item", "Value", "Source"),
               headers_assumed=("Assumption", "Adopted value", "Origin"),
               inverters="| Inverters | {n} × {model}, {each} kg each, {total} kg in total | PV-CR-02 |"),
}


def _table(headers, rows):
    lines = [table_row(*[bold(h) for h in headers]), "|" + "---|" * len(headers)]
    return "\n".join(lines + [table_row(*row) for row in rows])


def _numbered(items, empty):
    return "\n".join(f"{i}. {t}" for i, t in enumerate(items, 1)) if items else empty


def _bullets(items, empty):
    return "\n".join(f"- {t}" for t in items) if items else empty


class Presenter:
    def __init__(self, parameters, sheet):
        self.p, self.s = parameters, sheet
        self.w = WORDS[language.current()]

    def _extra_rows(self):
        """Rows after the calculated ones: the inverters when the design has them, then the declared rows."""
        s, g = self.s, self.s.generator
        rows = [] if s.inverter_total_kg is None else [self.w["inverters"].format(
            n=g.inverters, model=g.inverter_model or "–", each=compact(g.inverter_weight_kg),
            total=grouped(s.inverter_total_kg))]
        return rows + [table_row(r["item"], r["value"], r["source"]) for r in self.p.closed]

    def markers(self):
        s, g, p, w = self.s, self.s.generator, self.p, self.w
        mm = lambda metres: grouped(metres * 1000)  # noqa: E731
        markers = {
            "N": str(g.modules), "MODULE": f"{g.brand} {g.model}", "POWER": grouped(g.power_w),
            "TECHNOLOGY": g.technology, "DIMENSIONS": f"{mm(g.length_m)} × {mm(g.width_m)} × {mm(g.thickness_m)}",
            "WEIGHT": compact(g.weight_kg), "TOTAL_WEIGHT": grouped(s.total_weight_kg),
            "ORIENTATION": w["portrait"] if g.portrait else w["landscape"],
            "TILT": compact(g.tilt_deg), "AZIMUTH": compact(g.azimuth_deg),
            "RISE": number(s.rise_m), "PROJECTION": number(s.projection_m),
            "FRONT": grouped(p.test_load_front_pa), "REAR": grouped(p.test_load_rear_pa),
            "TEST_SOURCE": p.test_load_source,
            "ROWS": "–" if g.rows is None else str(g.rows),
            "PITCH": "–" if g.pitch_m is None else number(g.pitch_m, 3),
            "LENGTH": "–" if g.occupied_length_m is None else number(g.occupied_length_m, 1),
            "TABLE_EXTRA_ROWS": "\n".join(self._extra_rows()),
            "TABLE_ASSUMPTIONS": _table(w["headers_assumed"], [[r["item"], r["value"], r["origin"]]
                                                                for r in p.assumptions]),
            "QUESTIONS": _numbered(p.questions, w["none"]),
            "REMARKS": _bullets(p.remarks, w["no_remarks"]),
        }
        return markers
