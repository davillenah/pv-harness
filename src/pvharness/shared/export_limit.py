"""Export limit of a grid-connected project that delivers its surplus: wording and open matter.

The limit and the response time come from the design basis (``grid.export_limit_kw``, ``grid.export_response_s``).
When one is not declared no statement of compliance is made: the report says so and the matter stays open. The source
of the limit (``grid.export_limit_source``, optional validated text) is printed when declared; without it the report says
so and the matter stays open. Compliance is always for the utility to confirm.
"""
from pvharness.core import language
from pvharness.core.formatting import compact

LIMIT, RESPONSE, SOURCE = "export_limit_kw", "export_response_s", "export_limit_source"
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
                  "{source}; su cumplimiento debe ser confirmado por la distribuidora",
            "en": "Declared export limit of {limit} kW, with a declared response time of {response} s; "
                  "{source}; compliance is to be confirmed by the utility"}
SOURCE_TEXT = {"es": "fuente del límite: {source}", "en": "source of the limit: {source}"}
SOURCE_UNDECLARED = {"es": "la fuente del límite no está declarada", "en": "the source of the limit is not declared"}
CONTROLLER_OPEN = {
    "es": "No se especifican el controlador de inyección con limitación a prueba de fallas ni su tiempo de respuesta "
          "verificado.",
    "en": "The export controller with a fail-safe limit and its verified response time are not specified."}


def _missing(grid):
    """Which of the two values the design basis leaves out: ``both``, ``limit``, ``response`` or None."""
    absent = [key for key in (LIMIT, RESPONSE) if grid.get(key) is None]
    return {0: None, 2: "both"}.get(len(absent), "limit" if LIMIT in absent else "response")


def statement(grid):
    """Text of the export protection of a project that delivers its surplus: the declared values or the lack of them."""
    kind, code = _missing(grid), language.current()
    if kind is None:
        source = SOURCE_TEXT[code].format(source=grid[SOURCE]) if grid.get(SOURCE) else SOURCE_UNDECLARED[code]
        return DECLARED[code].format(limit=compact(grid[LIMIT]), response=compact(grid[RESPONSE]), source=source)
    return UNDECLARED[code][kind] + NO_STATEMENT[code]


def declared_limit_kw(connection, grid):
    """The declared export limit in kW of an exporting project, or None when there is none to apply."""
    if connection != EXPORT or grid.get(LIMIT) is None:
        return None
    return float(grid[LIMIT])


def open_matter(connection, grid):
    """The open matter of an exporting project whose limit is not fully declared, or None."""
    if connection != EXPORT:
        return None
    if _missing(grid) is None and grid.get(SOURCE):
        return None
    if _missing(grid) is None:
        return SOURCE_UNDECLARED[language.current()].capitalize() + "."
    return statement(grid) + "."


def controller_open_matter(connection, specified=False):
    """The open matter of an exporting project whose export controller and response time are not declared."""
    return CONTROLLER_OPEN[language.current()] if connection == EXPORT and not specified else None
