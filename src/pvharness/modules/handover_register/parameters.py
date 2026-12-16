"""Validated inputs of the register: certificates and inverter warranty are project inputs with their source."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    module_certificates: tuple
    inverter_certificates: tuple
    certificates_source: str
    inverter_warranty_years: object  # None while the inverter warranty is not declared
    warranty_source: str


def _source(reader, key, name):
    text = str(reader.raw(key, "")).strip()
    if not text:
        raise ParameterError(f"handover-register.{name}.{key}: say where the values come from")
    return text


def _list(reader, key, name):
    found = reader.raw(key, None)
    if not isinstance(found, list) or not found or not all(isinstance(x, str) and x.strip() for x in found):
        raise ParameterError(f"handover-register.{name}.{key}: a list of certificate names")
    return tuple(x.strip() for x in found)


def parse(raw):
    root = ParameterReader(raw, "handover-register")
    certificates, warranty = root.section("certificates"), root.section("warranty")
    years = None if warranty.raw("inverter_years", None) is None else warranty.number("inverter_years", 1, 40)
    return Parameters(_list(certificates, "modules", "certificates"), _list(certificates, "inverters", "certificates"),
                      _source(certificates, "source", "certificates"), years,
                      _source(warranty, "source", "warranty") if years is not None else "")
