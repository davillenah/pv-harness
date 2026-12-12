"""Presenter: study -> text of every template marker. No engineering calculation here."""
from pathlib import Path

from pvharness.core import clauses, language
from pvharness.core.formatting import bold, cells, compact, number
from pvharness.core.storage import read_json
from pvharness.modules.solar_resource.domain import critical_dates, surface_azimuth

LATEX_PERCENT = r"\;\%"


def degrees_minutes_seconds(value, positive, negative):
    seconds = round(abs(value) * 3600)
    degrees, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{degrees}°{minutes:02d}'{seconds:02d}\" {positive if value >= 0 else negative}"


def signed(value):
    return ("+" if value >= 0 else "-") + number(abs(value), 1)


def words():
    """Generic wording of the study in the language of the report."""
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def compass_point(azimuth, names):
    return names[int((azimuth % 360) / 22.5 + 0.5) % 16]


class Presenter:
    def __init__(self, parameters, study):
        self.p = parameters
        self.study = study
        self.days = parameters.method.days_per_month

    def markers(self):
        values = {}
        for part in (self._monthly, self._summary, self._sensitivity, self._verification, self._inputs,
                     self._figures, self._climate, self._critical_dates):
            values.update(part())
        values.update(clauses.render(words()["clauses"], values))  # a project may replace each one in its inputs
        return values

    def _normal(self):
        """Bearing of the normal of the reference axis that faces the equator."""
        facing = self.p.equator_azimuth
        candidates = [(self.p.structure_bearing + shift) % 360 for shift in (-90, 90)]
        return min(candidates, key=lambda c: abs((c - facing + 180) % 360 - 180))

    @staticmethod
    def _azimuth_effect(loss):
        """Sentence fragment: what the adopted azimuth does against the equator-facing one."""
        effect = words()["azimuth_effect"]
        kind = "none" if round(abs(loss), 1) == 0 else ("loss" if loss > 0 else "gain")
        return effect[kind].replace("@LOSS@", number(abs(loss), 1))

    def _azimuth_sentence(self, loss):
        """The whole sentence on the adopted azimuth: it collapses when the project already faces the equator."""
        said, p = words(), self.p
        same = round(abs(loss), 1) == 0 and p.azimuth_key == p.equator_azimuth
        return said["azimuth_same" if same else "azimuth_different"].format(
            azimuth=number(p.azimuth_key, 0), equator=number(p.equator_azimuth, 0), effect=self._azimuth_effect(loss))

    def _deviation(self):
        """Signed deviation of the adopted azimuth from that normal, in (-180, 180]."""
        raw = (self.p.plane.azimuth - self._normal()) % 360
        return raw - 360 if raw > 180 else raw

    def _figures(self):
        """Figure numbers follow the figures that exist: the site image is the project's own, so it is optional."""
        text, image = words(), self.p.project.get("site_image")
        first = 2 if image else 1
        return {"FIG_AZIMUTH": str(first), "FIG_SEQUENCE": str(first + 1), "FIG_SUN_PATH": str(first + 2),
                "FIG_DISC": str(first + 3), "FIG_MONTHLY": str(first + 4),
                "SITE_FIGURE": text["site_figure"].format(IMAGE=image, NUMBER=1) if image else "",
                "SITE_ANNEX": text["site_annex"].format(IMAGE=image) if image else "",
                "SITE_ANNEX_TITLED": text["annex_title"] + text["site_annex"].format(IMAGE=image) if image else ""}

    def _mean(self, getter):
        return sum(getter(m) * d for m, d in zip(self.study.months, self.days)) / 365.0

    def _column(self, getter, decimals=2):
        return [number(getter(m), decimals) for m in self.study.months]

    def _inputs(self):
        values = self._site()
        values.update(self._method())
        return values

    def _site(self):
        p, text = self.p, self.p.text
        return {
            "CLIENT": p.project["client"], "SITE": p.project["site"], "LOCALITY": p.project["locality"],
            "PROVINCE": p.project["province"], "COUNTRY": p.project["country"],
            "LATITUDE": number(p.latitude, 4),
            "LATITUDE_DMS": degrees_minutes_seconds(p.latitude, text["north"], text["south"]),
            "LONGITUDE": number(p.longitude, 4),
            "LONGITUDE_DMS": degrees_minutes_seconds(p.longitude, text["east"], text["west"]),
            "STANDARD_MERIDIAN": number(p.standard_meridian, 0), "TIME_ZONE": p.location["time_zone_note"],
            "ALTITUDE": str(p.location["altitude_m"]),
            "TILT": number(p.plane.tilt, 0), "AZIMUTH": number(p.plane.azimuth, 0),
            "AZIMUTH_CARDINAL": compass_point(p.plane.azimuth, text["compass"]),
            "AZIMUTH_DUFFIE": ("±180" if abs(surface_azimuth(p.plane.azimuth)) == 180 else number(surface_azimuth(p.plane.azimuth), 0)), "ALBEDO": number(p.plane.albedo, 2),
            "MOUNT_HEIGHT": compact(p.array["mount_height_m"]),
            "STRUCTURE_BEARING": number(p.structure_bearing, 2),
            "STRUCTURE_NORMAL": number(self._normal(), 2),
            "AZIMUTH_DEVIATION": number(self._deviation(), 2),
        }

    def _method(self):
        p, method = self.p, self.p.method
        meteo, reference, limits, albedo = p.meteo, p.reference, method.optimum_search, p.albedo_sweep
        start, end = meteo["period_start"], meteo["period_end"]
        mean_days = [n - sum(self.days[:m]) for m, n in enumerate(method.mean_day_numbers)]
        return {
            "SOLAR_CONSTANT_KW": number(p.solar_constant_kw, 3),
            "SOLAR_CONSTANT_W": number(p.solar_constant_kw * 1000, 0),
            "DATA_SOURCE": meteo["source"], "DATA_TOOL": meteo["tool"], "DATA_PERIOD": f"{start}–{end}",
            "DATA_YEARS": str(end - start + 1), "DATA_RESOLUTION_KM": str(meteo["resolution_km"]),
            "DATA_RESOLUTION_DEG": number(meteo["resolution_deg"], 2), "FEBRUARY_DAYS": str(self.days[1]),
            "ANNEX_SURVEY_DECADE": str(meteo["annex_survey_decade"]),
            "ROW_MEAN_DAY": cells([str(d) for d in mean_days]),
            "INTEGRATION_POINTS": str(method.integration_points),
            "MIN_COS_ZENITH": number(method.min_cos_zenith, 2),
            "SWEEP_TILT_MIN": str(limits["tilt_min"]), "SWEEP_TILT_MAX": str(limits["tilt_max"]),
            "SWEEP_AZ_MIN": str(limits["azimuth_min"]), "SWEEP_AZ_MAX": str(limits["azimuth_max"]),
            "ALBEDO_SENS_MIN": number(albedo[0], 2), "ALBEDO_SENS_MAX": number(albedo[-1], 2),
            "PLATEAU_TOLERANCE_PCT": str(method.plateau_tolerance_pct),
            "REF_STATION": reference["station"], "REF_STATION_LATITUDE": reference["station_latitude_latex"],
            "REF_TILT": str(reference["tilt"]), "REF_AZIMUTH": str(reference["azimuth"]),
        }

    def _monthly(self):
        annual = self.study.annual
        poa_day = round(annual.poa_daily, 2)
        beam = round(self._mean(lambda m: m.plane.beam), 2)
        ground = round(self._mean(lambda m: m.plane.ground), 2)
        day_numbers = [str(m.basics.day_number) for m in self.study.months]
        beam_share = beam / poa_day * 100
        clearness = round(annual.ghi_daily, 2) / round(self._mean(lambda m: m.basics.extraterrestrial), 2)

        def with_mean(getter):
            return cells(self._column(getter) + [number(self._mean(getter))])

        def with_total(getter, total):
            return cells(self._column(getter) + [total])

        return {
            "ROW_GHI_SOURCE": cells([number(v) for v in self.p.ghi] + [bold(number(annual.ghi_daily))]),
            "ROW_DAY_NUMBER": cells(day_numbers),
            "ROW_DAY_NUMBER_SUMMARY": cells(day_numbers + ["–"]),
            "ROW_DECLINATION": with_total(lambda m: m.basics.declination, "–"),
            "ROW_SUNSET_ANGLE": with_mean(lambda m: m.basics.sunset_angle),
            "ROW_DAY_LENGTH": with_mean(lambda m: m.day_length),
            "ROW_EXTRATERRESTRIAL": with_mean(lambda m: m.basics.extraterrestrial),
            "ROW_GHI": with_total(lambda m: m.basics.ghi, number(annual.ghi_daily)),
            "ROW_CLEARNESS_INDEX": cells(self._column(lambda m: m.basics.clearness, 3) + [number(clearness, 3)]),
            "ROW_DIFFUSE_HORIZONTAL": with_mean(lambda m: m.basics.diffuse),
            "ROW_BEAM_HORIZONTAL": with_mean(lambda m: m.beam_horizontal),
            "ROW_BEAM_NORMAL": with_mean(lambda m: m.beam_normal),
            "ROW_TRANSPOSITION_FACTOR": with_total(lambda m: m.transposition_factor,
                                                   number(annual.transposition_factor)),
            "ROW_BEAM_FACTOR": with_total(lambda m: m.beam_factor, number(annual.beam_factor)),
            "ROW_POA": cells([bold(number(m.plane.total)) for m in self.study.months]
                             + [bold(number(annual.poa_daily))]),
            "ROW_POA_BEAM": with_total(lambda m: m.plane.beam, bold(number(beam))),
            # annual closure: beam + diffuse + reflected = total
            "ROW_POA_DIFFUSE": with_total(lambda m: m.plane.sky, bold(number(poa_day - beam - ground))),
            "ROW_POA_REFLECTED": with_total(lambda m: m.plane.ground, bold(number(ground))),
            "BEAM_SHARE_PCT": number(beam_share, 0),
            "DIFFUSE_SHARE_PCT": number(100 - beam_share, 0),
        }

    def _critical_dates(self):
        """Table of the sun on the solstices and the equinoxes, from the pure geometry."""
        said = words()["critical_dates"]

        def clock(hours):
            minutes = round(hours * 60)
            return f"{minutes // 60:02d}:{minutes % 60:02d}"

        rows = [said["headers"], ["---"] * len(said["headers"])]
        for found in critical_dates(self.p.latitude, self.p.longitude, self.p.standard_meridian):
            event = said["events"][found.key]
            rows.append([f"**{event['name']}**", event["date"], f"${number(found.declination)}^\\circ$",
                         f"{number(found.noon_altitude, 1)}°", f"{clock(found.sunrise_h)} / {clock(found.sunset_h)}",
                         f"{number(found.day_length_h, 1)} h"])
        return {"CRITICAL_DATES_TABLE": "\n".join(f"| {cells(row)} |" for row in rows)}

    def _climate(self):
        """Koppen-Geiger type with the variables that decided it, or the open matter without precipitation."""
        said, climate = words()["climate"], self.study.climate
        if climate is None:
            return {"CLIMATE_TEXT": said["open"], "CLIMATE_TABLE": "", "CLIMATE_CODE": "–"}
        names, code = said["names"], climate.code
        if code[0] == "E":
            name = f"{names['E']}, {names[code]}"
        elif code[0] == "B":
            name = f"{names['B']}, {names[code[:2]]}, {names[code[2]]}"
        elif code[0] == "A":
            name = f"{names['A']}, {names[code]}"
        else:
            name = f"{names[code[0]]}, {names[code[1]]}, {names[code[2]]}"
        decimals, scale = {"tmon10": 0, "map": 0}, {}
        rows = [[label, symbol, number(getattr(climate.indices, key) * scale.get(key, 1), decimals.get(key, 1)), unit]
                for label, symbol, key, unit in said["rows"]]
        table = "\n".join(f"| {cells(row)} |" for row in [said["headers"], ["---"] * 4] + rows)
        source = self.p.meteo.get("precipitation_source", "")
        return {"CLIMATE_TEXT": said["intro"].format(SOURCE=source, CODE=code, NAME=name),
                "CLIMATE_TABLE": table, "CLIMATE_CODE": code}

    def _summary(self):
        s, annual, names = self.study, self.study.annual, self.p.text["month_long"]
        ghi, poa = annual.ghi_daily, annual.poa_daily
        values = {
            "GHI_DAILY": number(ghi), "GHI_ANNUAL": number(ghi * 365, 0), "GHI_ANNUAL_PRECISE": number(ghi * 365),
            "GHI_ANNEX": number(s.ghi_annex), "GHI_NASA": number(s.ghi_nasa),
            "GHI_DIFF_ANNEX_PCT": number((ghi / s.ghi_annex - 1) * 100, 1),
            "GHI_DIFF_NASA_PCT": number((1 - ghi / s.ghi_nasa) * 100, 1),
            "POA_DAILY": number(poa), "POA_ANNUAL": number(poa * 365, 0),
            "TILT_GAIN_PCT": number((annual.transposition_factor - 1) * 100, 1),
            "TRANSPOSITION_FACTOR_ANNUAL": number(annual.transposition_factor),
        }
        for prefix, month in (("CRITICAL", annual.worst), ("PEAK", annual.peak)):
            total = s.months[month].plane.total
            values.update({f"{prefix}_MONTH": names[month], f"{prefix}_MONTH_CAP": names[month].capitalize(),
                           f"{prefix}_POA_DAILY": number(total),
                           f"{prefix}_POA_MONTH": number(total * self.days[month], 1)})
        return values

    def _sensitivity(self):
        s, p = self.study, self.p
        tilt, azimuth, albedo = s.tilt_sensitivity, s.azimuth_sensitivity, s.albedo_sensitivity
        tilt_max = max(tilt.values())
        best_tilt = max(tilt, key=tilt.get)
        plateau = [int(k) for k, v in tilt.items() if round((1 - v / tilt_max) * 100, 1) <= p.method.plateau_tolerance_pct]
        keys = p.albedo_sweep
        span = abs(round(albedo[str(keys[-1])], 2) - round(albedo[str(keys[0])], 2))  # of the values the table prints
        tilt_loss = number(100 - tilt[str(p.tilt_key)] / tilt_max * 100, 1)

        def header(sweep, adopted):
            return cells([bold(str(k)) if k == adopted else str(k) for k in sweep])

        def align(sweep):
            return cells([":---:"] * len(sweep))

        def row(values, adopted, decimals=2, scale=1.0):
            texts = ((k, number(v * scale, decimals)) for k, v in values.items())
            return cells([bold(text) if k == str(adopted) else text for k, text in texts])

        return {
            "POA_OPTIMUM": number(s.optimum.value), "TILT_OPTIMUM": number(s.optimum.tilt, 1),
            "AZIMUTH_OPTIMUM": number(s.optimum.azimuth, 0),
            "UTILIZATION_PCT": number(s.utilization_pct, 1),
            "UTILIZATION_LOSS_PCT": number(max(0.0, 100 - s.utilization_pct), 1),
            "TILT_FLAT_NOTE": self._flat_note(tilt),
            **self._albedo_table(albedo),
            "ROW_TILT_SENS_ALIGN": align(p.tilt_sweep), "ROW_AZIMUTH_SENS_ALIGN": align(p.azimuth_sweep),
            "ROW_TILT_SENS_HEADER": header(p.tilt_sweep, p.tilt_key),
            "ROW_TILT_SENS_POA": row(tilt, p.tilt_key),
            "ROW_TILT_SENS_RELATIVE": row(tilt, p.tilt_key, 1, 100 / tilt_max),
            "ROW_AZIMUTH_SENS_HEADER": header(p.azimuth_sweep, p.azimuth_key),
            "ROW_AZIMUTH_SENS_POA": row(azimuth, p.azimuth_key),
            "ROW_AZIMUTH_SENS_RELATIVE": row(azimuth, p.azimuth_key, 1, 100 / azimuth[str(p.equator_azimuth)]),
            "SAME_AZIMUTH_NOTE": self._same_azimuth_note(number(tilt[best_tilt]), number(float(best_tilt), 0),
                                                         number(tilt[str(p.tilt_key)] / tilt[best_tilt] * 100, 1)),
            **self._azimuth_texts(100 - azimuth[str(p.azimuth_key)] / azimuth[str(p.equator_azimuth)] * 100),
            "AZIMUTH_EQUATOR": str(p.equator_azimuth),
            "TILT_LOSS_PCT": tilt_loss,
            "ALBEDO_EFFECT_PCT": number(span / round(albedo[str(p.plane.albedo)], 2) * 100, 1),
            "TILT_MAX_AT_AZIMUTH": number(float(best_tilt), 0), "POA_MAX_AT_AZIMUTH": number(tilt[best_tilt]),
            "UTILIZATION_AT_AZIMUTH_PCT": number(tilt[str(p.tilt_key)] / tilt[best_tilt] * 100, 1),
            "PLATEAU_TILT_MIN": str(min(plateau)), "PLATEAU_TILT_MAX": str(max(plateau)),
        }

    def _same_azimuth_note(self, maximum, tilt_max, utilization):
        """The comparison at the adopted azimuth, which says nothing new when the optimum already has that azimuth."""
        if self.study.optimum.azimuth == self.p.plane.azimuth:
            return ""
        return words()["same_azimuth_note"].format(az=number(self.p.plane.azimuth, 0), max=maximum, tilt_max=tilt_max,
                                                    tilt=number(self.p.plane.tilt, 0), util=utilization)

    def _albedo_table(self, albedo):
        """Header, alignment and values of the albedo sweep; the adopted albedo in bold."""
        keys, adopted = self.p.albedo_sweep, self.p.plane.albedo
        mark = lambda key, text: bold(text) if key == adopted else text
        return {"ROW_ALBEDO_SENS_ALIGN": cells([":---:"] * len(keys)),
                "ROW_ALBEDO_SENS_HEADER": cells([mark(k, number(k, 2)) for k in keys]),
                "ROW_ALBEDO_SENS_POA": cells([mark(k, number(albedo[str(k)])) for k in keys])}

    def _azimuth_texts(self, loss):
        return {"AZIMUTH_LOSS_PCT": number(loss, 1), "AZIMUTH_SENTENCE": self._azimuth_sentence(loss),
                "AZIMUTH_EFFECT": self._azimuth_effect(loss)}

    def _flat_note(self, tilt):
        """The horizontal plane of the sweep against the global horizontal irradiation of the series."""
        if "0" not in tilt and "0.0" not in tilt:
            return ""
        flat = tilt.get("0", tilt.get("0.0"))
        gap = (1 - flat / self.study.annual.ghi_daily) * 100
        return words()["flat_note"].format(gap=number(gap, 1), cos_zenith=number(self.p.method.min_cos_zenith, 2))

    def _verification(self):
        s, annual = self.study, self.study.annual
        poa_day = round(annual.poa_daily, 2)
        reference, model = self.p.reference["monthly_r"], s.reference_ratios

        def difference(value):
            return (round(value, 2) / poa_day - 1) * 100

        def comparison(ghi, poa):
            return cells([number(ghi), number(poa), number(poa * 365, 0), f"${signed(difference(poa))}{LATEX_PERCENT}$"])

        deviation = sum(abs(m.plane.total / m.plane_closed_total - 1) for m in s.north) / 12 * 100
        return {
            "CLOSED_FORM_DEVIATION_PCT": number(deviation, 1),
            "ROW_REF_R_ANNEX": cells([number(v) for v in reference] + [bold(number(sum(reference) / 12))]),
            "ROW_REF_R_MODEL": cells([number(v) for v in model] + [bold(number(sum(model) / 12))]),
            "REF_R_MODEL_MEAN": number(sum(model) / 12),
            "REF_R_MAX_DIFF": number(max(abs(round(m, 2) - r) for m, r in zip(model, reference))),
            "ROW_COMPARE_ADOPTED": cells([bold(number(annual.ghi_daily)), bold(number(annual.poa_daily)),
                                          bold(number(annual.poa_daily * 365, 0)), bold("—")]),
            "ROW_COMPARE_PVGIS": comparison(annual.ghi_daily, s.poa_pvgis),
            "ROW_COMPARE_NASA": comparison(s.ghi_nasa, s.poa_nasa),
            "ROW_COMPARE_ANNEX": comparison(s.ghi_annex, s.poa_annex),
            "POA_PVGIS": number(s.poa_pvgis),
            "POA_DIFF_PVGIS_PCT": number((1 - poa_day / round(s.poa_pvgis, 2)) * 100, 1),
            "POA_DIFF_ANNEX_PCT": number(abs(difference(s.poa_annex)), 1),
            "SOURCE_SPREAD_MIN_PCT": signed(difference(s.poa_annex)),
            "SOURCE_SPREAD_MAX_PCT": signed(max(difference(s.poa_pvgis), difference(s.poa_nasa))),
        }
