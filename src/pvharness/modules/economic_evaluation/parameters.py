"""Design parameters of the economic evaluation. Money figures may be unknown (null)."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader

REQUIRED = ("capex", "opex_annual", "tariff", "discount_rate")


@dataclass(frozen=True)
class Parameters:
    capex: object
    opex_annual: object
    tariff: object
    discount_rate: object
    tariff_escalation: float
    text: dict

    @property
    def missing(self):
        return tuple(name for name in REQUIRED if getattr(self, name) is None)


def _optional(reader, name, low, high=None):
    if reader.raw(name, None) is None:
        return None
    return reader.number(name, low, high)


def parse(raw):
    root = ParameterReader(raw, "economic-evaluation")
    money = root.section("money")
    unknown = set(money.data) - set(REQUIRED) - {"tariff_escalation"}
    if unknown:
        raise ParameterError(f"economic-evaluation.money: unknown keys {sorted(unknown)}")
    return Parameters(_optional(money, "capex", 0.01), _optional(money, "opex_annual", 0),
                      _optional(money, "tariff", 0), _optional(money, "discount_rate", 0, 1),
                      money.number("tariff_escalation", -0.5, 1), root.section("output_text").data)
