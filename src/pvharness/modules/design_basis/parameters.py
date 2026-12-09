"""Design parameters of the design basis. See docs/design-parameters.md."""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.parameters import ParameterReader
from pvharness.shared import basis

SOURCE_KEY, MAX_SOURCE = "export_limit_source", 200  # where the limit comes from (utility letter, norm)
OPTIONAL_EXPORT = ("export_limit_kw", "export_response_s")  # the limit of the injection and how fast it acts


@dataclass(frozen=True)
class Parameters:
    geometry: object
    conditions: object
    country: object  # the data of the site and the load are optional: a study that needs them says so
    grid: object
    load: object
    text: dict
    posts: object = None  # the posts under the tables, only when the user declares them


def grid_profile(reader):
    """The grid data as declared. The export limit and its response time are optional validated numbers: they are
    published only when declared (null counts as not declared)."""
    profile = {key: value for key, value in reader.data.items() if key not in OPTIONAL_EXPORT or value is not None}
    for key in OPTIONAL_EXPORT:
        if key in profile:
            reader.number(key, minimum=0)
    return {**profile, **_source(reader)}


def _source(reader):
    """The declared source of the export limit: a short text without the markers of a template, or nothing."""
    if reader.raw(SOURCE_KEY, None) is None:
        return {}
    value = reader.text(SOURCE_KEY).strip()
    if not value or len(value) > MAX_SOURCE or "@@" in value:
        raise ParameterError(f"design-basis.grid.{SOURCE_KEY} must be a text of 1 to {MAX_SOURCE} characters")
    return {SOURCE_KEY: value}


SECTION_KINDS = {"circular": ("diameter_m",), "square": ("side_m",), "rectangular": ("width_m", "height_m")}


def posts_declaration(reader):
    """The declared posts as published: where they stand along a table, how deep they are buried and their section.

    Nothing is calculated or completed: a post that is not declared is not drawn, and the declaration carries its source."""
    offsets = reader.raw("along_offsets_m")
    if not isinstance(offsets, list) or not offsets or not all(
            isinstance(v, (int, float)) and not isinstance(v, bool) for v in offsets):
        raise ParameterError("design-basis.posts.along_offsets_m: expected a list of numbers (metres from the centre of the table)")
    kind = reader.text("section")
    if kind not in SECTION_KINDS:
        raise ParameterError(f"design-basis.posts.section: use one of {', '.join(SECTION_KINDS)}")
    source = reader.text("source").strip()
    if not source or len(source) > MAX_SOURCE or "@@" in source:
        raise ParameterError(f"design-basis.posts.source must be a text of 1 to {MAX_SOURCE} characters")
    data = {"along_offsets_m": [float(v) for v in offsets], "embedment_m": reader.number("embedment_m", 0), "section": kind,
            **{name: reader.number(name, 0.001) for name in SECTION_KINDS[kind]}}
    if reader.raw("wall_m", None) is not None:
        data["wall_m"] = reader.number("wall_m", 0.0005)
    return data


def parse(raw):
    root = ParameterReader(raw, "design-basis")
    return Parameters(basis.geometry(root.section("geometry")), basis.conditions(root.section("conditions")),
                      root.text("country") if root.raw("country", None) else None,
                      grid_profile(root.section("grid")) if root.raw("grid", None) else None,
                      basis.load(root.section("load")) if root.raw("load", None) else None,
                      root.raw("output_text", {}),
                      posts_declaration(root.section("posts")) if root.raw("posts", None) else None)
