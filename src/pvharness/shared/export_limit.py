"""Export limit of a grid-connected project that delivers its surplus: wording and open matter.

The limit and the response time come from the design basis (``grid.export_limit_kw``, ``grid.export_response_s``).
When one is not declared no statement of compliance is made: the report says so and the matter stays open.
"""
from pvharness.core import language
from pvharness.core.formatting import compact

LIMIT, RESPONSE = "export_limit_kw", "export_response_s"
EXPORT = "export"
UNDECLARED = {
    "es": dict(both="No se declaran el límite de inyección ni el tiempo de respuesta",
               limit="No se declara el límite de inyección",
               response="No se declara el tiempo de respuesta de la limitación"),
    "en": dict(both="The export limit and the response time are not declared",
               limit="The export limit is not declared",
               response="The response time of the export limitation is not declared")}
NO_STATEMENT = {"es": ": no se hace ninguna afirmación de cumplimiento de la inyección a la red",
                "en": ": no export-compliance statement is made"}
DECLARED = {"es": "Límite de inyección declarado de {limit} kW, con tiempo de respuesta declarado de {response} s; "
                  "su cumplimiento lo confirma la distribuidora",
            "en": "Declared export limit of {limit} kW, with a declared response time of {response} s; "
                  "compliance is confirmed by the utility"}


def _missing(grid):
    """Which of the two values the design basis leaves out: ``both``, ``limit``, ``response`` or None."""
    absent = [key for key in (LIMIT, RESPONSE) if grid.get(key) is None]
    return {0: None, 2: "both"}.get(len(absent), "limit" if LIMIT in absent else "response")


def statement(grid):
    """Text of the export protection of a project that delivers its surplus: the declared values or the lack of them."""
    kind, code = _missing(grid), language.current()
    if kind is None:
        return DECLARED[code].format(limit=compact(grid[LIMIT]), response=compact(grid[RESPONSE]))
    return UNDECLARED[code][kind] + NO_STATEMENT[code]


def open_matter(connection, grid):
    """The open matter of an exporting project whose limit is not fully declared, or None."""
    if connection != EXPORT or _missing(grid) is None:
        return None
    return statement(grid) + "."
