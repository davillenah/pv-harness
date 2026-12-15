"""Adapter: contract values published by earlier modules -> facts of the lists."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Design:
    facts: dict
    strings: tuple
    feeder_length_m: float


def build(r):
    sheet, unit, feeder = r["pv_module.datasheet"], r["inverter.unit"], r["ac.feeder"]
    strings = r["dc.strings"]
    facts = dict(
        modules=r["layout.module_count"], kwp=r["layout.dc_power"], inverters=r["inverter.units"],
        strings=len(strings), module_brand=sheet["brand"], module_model=sheet["model"],
        module_power=sheet["pmax_w"], inverter_brand=unit["brand"], inverter_model=unit["model"],
        inverter_power=unit["pac_nom_kw"], dc_section=r["dc.section"], ac_section=feeder["section_mm2"],
        breaker=feeder["breaker_a"], main_breaker=feeder["main_breaker_a"], rcd=feeder["rcd_ma"],
        ct_ratio=r.get("ac.ct_ratio"), structure_length=r["structure.geometry"]["length_m"],
        dc_cable_m=round(sum(s["circuit_length_m"] for s in strings), 1),
        ac_cable_m=r["inverter.units"] * feeder["length_m"],
        **{f"bypass_{k}": v for k, v in (r.get("dc.bypass") or {}).items()})
    return Design(facts, tuple(strings), feeder["length_m"])
