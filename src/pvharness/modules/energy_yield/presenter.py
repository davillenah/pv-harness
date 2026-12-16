"""Texts of the yield memo that belong to no single part: the solar resource and the IEC 61724-1 indicators, where
the losses come from, the parts that did not run and the aspects of the model that stay open (never assumed)."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import bold, grouped, number, table_row
from pvharness.core.storage import read_json
from pvharness.modules.energy_yield import indicators
from pvharness.modules.energy_yield.production import domain

# Aspects of the loss chain without a method in the harness yet (backlog CHG-212): each says so in its section and is
# an open matter that stops the issue of the memo.
OPEN = ("low_light", "lid_quality", "availability", "bifacial", "wind", "co2")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def open_topics(results):
    """The open aspects of this project: each leaves the list once the data of its method are declared."""
    p = results.of("production").parameters
    months = results.available.get("solar.monthly", ()) if hasattr(results, "available") else ()
    closed = {"co2": p.emissions is not None, "lid_quality": p.losses.module_declared,
              "availability": p.losses.operation_declared,
              "wind": bool(months) and all(m.get("wind") is not None for m in months),
              "low_light": p.low_light is not None, "bifacial": p.module_faces == "monofacial" or getattr(p, "bifacial", None) is not None}
    return tuple(t for t in OPEN if not closed.get(t, False))


def _bifacial(said, results):
    production = results.of("production")
    p = production.parameters
    if p.bifacial is None:
        return said["closed"]["bifacial"].format(source=p.module_faces_source)
    b = p.bifacial
    return said["closed"]["bifacial_gain"].format(
        gain=number(production.results.context.system.bifacial_gain_pct), bifaciality=number(b.bifaciality_pct, 0),
        shading=number(b.rear_shading_pct, 1), mismatch=number(b.rear_mismatch_pct, 1), source=b.source)


def open_matters(results):
    said = words()
    return [said["open_blocker"].format(name=said["open_names"][topic]) for topic in open_topics(results)]


def _low_light(said, results):
    production = results.of("production")
    declared = production.parameters.low_light
    k1, k2 = domain.low_light_coefficients(declared.points)
    loss = dict(production.results.study.fixed_losses)["low_light"]
    points = ", ".join(said["low_light"]["point"].format(g=number(g, 0), eta=number(eta, 1)) for g, eta in declared.points)
    return said["low_light"]["text"].format(points=points, source=declared.source, k1=number(k1, 4), k2=number(k2, 4),
                                            loss=number(loss, 2))


def _dc_energy(said, results):
    """Monthly energy at the output of the DC field next to the AC energy delivered."""
    production = results.of("production").results
    dc = domain.dc_energy(production.context.system, production.study)
    ac = production.study.energy_months
    table = [table_row(*[bold(h) for h in said["dc_energy"]["headers"]]), "|:---|:---:|:---:|:---:|"]
    table += [table_row(name, grouped(d), grouped(a), number(100 * a / d, 1)) for name, d, a in zip(said["months"], dc, ac)]
    table.append(table_row(*(bold(c) for c in (said["year"], grouped(sum(dc)), grouped(sum(ac)),
                                                number(100 * sum(ac) / sum(dc), 1)))))
    return said["dc_energy"]["text"] + "\n\n" + "\n".join(table)


def _wind(said, results):
    """Monthly mean wind speed declared in the solar study, with its source."""
    months, source = results.available["solar.monthly"], results.available.get("solar.summary", {}).get("wind_source", "")
    table = [table_row(*[bold(h) for h in said["wind"]["headers"]]), "|:---|:---:|"]
    table += [table_row(name, number(m["wind"], 1)) for name, m in zip(said["months"], months)]
    table.append(table_row(bold(said["year"]), bold(number(sum(m["wind"] for m in months) / len(months), 1))))
    return said["wind"]["text"].format(source=source) + "\n\n" + "\n".join(table)


def _co2(said, results):
    """Avoided emissions: energy times the emission factor of the grid (E · f / 1000, in t)."""
    production = results.of("production")
    study, factor = production.results.study, production.parameters.emissions
    years = production.parameters.degradation.years
    return said["co2"].format(factor=number(factor.factor_kg_kwh, 3), source=factor.source, year=factor.year,
                              energy=grouped(study.yearly[0]), first=number(study.yearly[0] * factor.factor_kg_kwh / 1000, 1),
                              years=years, accumulated=grouped(study.accumulated),
                              total=grouped(study.accumulated * factor.factor_kg_kwh / 1000))


def absent(name, available):
    """Markers of a part that did not run: the shading study gives the incidence loss when the site part is absent."""
    found = dict(words()["absent"][name])
    incidence = available.get("shading.incidence_loss")
    return {key: value.format(incidence="–" if incidence is None else number(incidence)) for key, value in found.items()}


def _resource_table(said, months):
    rows = indicators.resource(months)
    table = [table_row(*[bold(h) for h in said["resource_headers"]]), "|:---|:---:|:---:|:---:|:---:|"]
    table += [table_row(name, number(r.ghi_kwh_m2, 1), number(r.dhi_kwh_m2, 1), number(r.poa_kwh_m2, 1),
                        number(r.ambient_c, 1)) for name, r in zip(said["months"], rows)]
    table.append(table_row(bold(said["year"]), bold(number(sum(r.ghi_kwh_m2 for r in rows), 0)),
                           bold(number(sum(r.dhi_kwh_m2 for r in rows), 0)),
                           bold(number(sum(r.poa_kwh_m2 for r in rows), 0)),
                           bold(number(sum(r.ambient_c for r in rows) / len(rows), 1))))
    return "\n".join(table)


def _indicator_table(said, found):
    names = said["months"] + [said["year"]]
    table = [table_row(*[bold(h) for h in said["indicator_headers"]]), "|:---|:---:|:---:|:---:|:---:|"]
    for index, (name, m) in enumerate(zip(names, found)):
        cells = [name, number(m.poa_kwh_m2, 1), number(m.reference_yield, 1), number(m.final_yield, 1),
                 number(100 * m.performance_ratio, 1)]
        table.append(table_row(*(bold(c) for c in cells) if index == len(names) - 1 else cells))
    return "\n".join(table)


def monthly_indicators(results):
    production = results.of("production").results
    # the reference reads the irradiation of the whole field, which the surfaces with other planes move
    return indicators.monthly(production.context.system.months, production.study.energy_months,
                              production.context.system.kwp)


def _loss_source(said, results):
    source = said["loss_source"]
    if results.has("site"):
        declared = results.of("site").parameters.obstacle_loss_pct is not None
        first = source["site"].format(obstacles=said["obstacles_declared"] if declared else "")
    else:
        first = source["shading"]
    return first + (source["rows"] if results.has("rows") else source["no_rows"])


def markers(results):
    said = words()
    months = results.available["solar.monthly"]
    found = monthly_indicators(results)
    topics = open_topics(results)
    opened = {f"OPEN_{topic.upper()}": said["open"][topic] for topic in topics}
    if "co2" not in topics:
        opened["OPEN_CO2"] = _co2(said, results)
    if "wind" not in topics:
        opened["OPEN_WIND"] = _wind(said, results)
    if "bifacial" not in topics:
        opened["OPEN_BIFACIAL"] = _bifacial(said, results)
    if "low_light" not in topics:
        opened["OPEN_LOW_LIGHT"] = _low_light(said, results)
    opened["OPEN_DC_ENERGY"] = _dc_energy(said, results)
    if getattr(results.of("production").parameters, "cable_losses", "rated") == "hourly":
        opened["OPEN_DC_ENERGY"] = said["cable_hourly"] + " " + opened["OPEN_DC_ENERGY"]
    losses = results.of("production").parameters.losses
    if "lid_quality" not in topics:
        opened["OPEN_LID_QUALITY"] = said["closed"]["lid_quality"].format(
            lid=number(losses.lid_pct), quality=number(losses.quality_pct), source=losses.module_source)
    extra = _site_and_letid(said, losses)
    if extra:
        opened["OPEN_LID_QUALITY"] = f"{opened['OPEN_LID_QUALITY']} {extra}"
    if "availability" not in topics:
        opened["OPEN_AVAILABILITY"] = said["closed"]["availability"].format(
            unavailability=number(losses.unavailability_pct), auxiliary=number(losses.auxiliary_pct),
            source=losses.operation_source)
    return {"MEMO_RESOURCE_TABLE": _resource_table(said, months),
            "MEMO_TRANSPOSITION_GAIN": number(indicators.transposition_gain_pct(months), 1),
            "MEMO_INDICATOR_TABLE": _indicator_table(said, found),
            "MEMO_YR": number(found[-1].reference_yield, 0), "MEMO_YF": number(found[-1].final_yield, 0),
            "MEMO_PR_IEC": number(100 * found[-1].performance_ratio, 1),
            "MEMO_LOSS_SOURCE": _loss_source(said, results),
            "MEMO_LATITUDE": number(results.available["site.latitude"], 2),
            "MEMO_LONGITUDE": number(results.available["site.longitude"], 2) if "site.longitude" in results.available else "–",
            "MEMO_ALBEDO": number(results.available["array.albedo"], 2),
            "MEMO_OPEN_SUMMARY": said["open_summary"].format(
                count=len(topics), names=", ".join(said["open_names"][t] for t in topics)) if topics
            else said["open_summary_none"], **opened}


def _site_and_letid(said, losses):
    """The LeTID, snow and spectral losses, each said only when declared (CHG-263)."""
    parts = []
    if getattr(losses, "letid_pct", None) is not None:
        parts.append(said["closed"]["letid"].format(letid=number(losses.letid_pct), source=losses.module_source))
    site = [(key, getattr(losses, f"{key}_pct", None)) for key in ("snow", "spectral")]
    for key, value in site:
        if value is not None:
            parts.append(said["closed"][key].format(value=number(value), source=losses.site_source))
    return " ".join(parts)

