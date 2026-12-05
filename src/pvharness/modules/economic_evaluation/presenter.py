"""Spanish texts of the report. Wording comes from the inputs."""
from pvharness.core.formatting import bold, grouped, number, table_row


class Presenter:
    def __init__(self, parameters, plant, study):
        self.p, self.plant, self.study = parameters, plant, study
        self.text = parameters.text

    def _values(self):
        indicators = self.study.indicators
        if indicators is None:
            return [self.text["undefined"]] * 4
        rate, years = indicators.irr, indicators.payback_years
        return [
            grouped(indicators.npv),
            self.text["undefined"] if rate is None else number(rate * 100, 1) + " %",
            self.text["over"].format(years=self.plant.years) if years is None
            else self.text["years"].format(years=years),
            self.text["per_kwh"].format(value=number(indicators.lcoe, 3)),
        ]

    def _table(self):
        rows = [table_row(*[bold(h) for h in self.text["headers"]]), "|---|---|"]
        rows += [table_row(name, value) for name, value in zip(self.text["indicators"], self._values())]
        return "\n".join(rows)

    def _conclusion(self, state):
        """A known tariff gives the value of the first year even when the indicators cannot be evaluated."""
        conclusion = self.text["conclusion"][state]
        if self.study.indicators is not None or self.p.tariff is None:
            return conclusion
        return conclusion + " " + self.text["tariff_known"].format(
            tariff=number(self.p.tariff, 3), value=grouped(self.plant.energy_kwh * self.p.tariff))

    def markers(self):
        state = "loaded" if self.study.indicators is not None else "pending"
        return {
            "KWP": number(self.plant.kwp), "E1": grouped(self.plant.energy_kwh), "YEARS": str(self.plant.years),
            "ACCUMULATED": grouped(self.study.accumulated), "DATA_STATUS": self.text["status"][state],
            "TABLE_INDICATORS": self._table(), "CONCLUSION": self._conclusion(state),
        }
