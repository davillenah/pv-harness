"""What kind of installation a project is, and which modules can work with it.

A module declares in its manifest the installations its method covers and the ones its report wording assumes.
Outside the method the module is not run: no other method is borrowed. Outside the wording the report is produced
but stays an open matter.
"""
from dataclasses import dataclass

from pvharness.core.errors import ProjectError
from pvharness.core.parameters import ParameterReader

DIMENSIONS = {
    "mounting": ("existing-structure", "flat-roof", "pitched-roof", "ground", "carport", "facade", "floating",
                 "tracker"),
    "connection": ("zero-export", "export", "off-grid", "hybrid", "pumping"),
    "phases": (1, 2, 3),
    "voltage": ("low", "medium"),
    "inverter": ("string", "micro", "optimizer", "central"),
}
CONNECTIONS = {"on-grid": ("zero-export", "export"), "off-grid": ("off-grid", "pumping"), "hybrid": ("hybrid",)}
METHOD, WORDING = "method", "wording"
LAYOUT_FRAME = "layout.frame"  # published by the layout; tells whether the user defined the areas

NAMES = {"es": dict(mounting="montaje", connection="conexión", phases="fases", voltage="nivel de tensión",
                    inverter="tipo de inversor", country="país"),
         "en": dict(mounting="mounting", connection="connection", phases="phases", voltage="voltage level",
                    inverter="inverter type", country="country")}
MESSAGES = {
    "es": dict(method="No hay método para {cases}: el documento no se calculó.",
               needs="No se calculó porque necesita resultados de: {modules}.",
               generic="No hay redacción propia para «{value}»: se usa la genérica, que debe revisarse.",
               outdated="Queda un documento publicado antes, ahora desactualizado: {paths}.",
               areas="El cálculo describe solo la estructura de referencia y no las áreas definidas por el usuario.",
               wording="La redacción del documento supone otra instalación ({cases}): debe revisarse."),
    "en": dict(method="There is no method for {cases}: the document was not calculated.",
               needs="Not calculated because it needs results of: {modules}.",
               generic="There is no wording for «{value}»: the generic one is used and must be reviewed.",
               outdated="A document published earlier remains and is now outdated: {paths}.",
               areas="The calculation describes the reference structure only, not the areas defined by the user.",
               wording="The wording of the document assumes another installation ({cases}): it must be reviewed.")}


@dataclass(frozen=True)
class Installation:
    mounting: str
    connection: str
    phases: int
    voltage: str
    inverter: str
    country: str

    def unmet(self, constraints):
        """Dimensions whose value is not among those a module accepts."""
        return [(name, getattr(self, name)) for name, accepted in constraints.items()
                if getattr(self, name) not in accepted]

    def describe(self):
        return ", ".join(f"{name} {getattr(self, name)}" for name in (*DIMENSIONS, "country"))


def parse(raw, system_type):
    """The installation of a project, or None when the project does not declare one."""
    if raw is None:
        return None
    reader = ParameterReader(raw, "project.installation")
    values = {}
    for name, allowed in DIMENSIONS.items():
        value = reader.integer(name, 1) if name == "phases" else reader.text(name)
        if value not in allowed:
            raise ProjectError(f"project.installation.{name}: use one of {', '.join(map(str, allowed))}")
        values[name] = value
    if values["connection"] not in CONNECTIONS[system_type]:
        raise ProjectError(f"project.installation.connection: a {system_type} system uses "
                           f"{' or '.join(CONNECTIONS[system_type])}")
    return Installation(**values, country=reader.text("country"))


def check_constraints(constraints):
    """Names and values a manifest uses must exist. Returns the first problem found, or None."""
    for kind, dimensions in constraints.items():
        if kind not in (METHOD, WORDING):
            return f"unknown installation constraint {kind!r}"
        for name, accepted in dimensions.items():
            if name != "country" and name not in DIMENSIONS:
                return f"unknown installation dimension {name!r}"
            unknown = [v for v in accepted if name != "country" and v not in DIMENSIONS[name]]
            if unknown:
                return f"unknown {name}: {unknown}"
    return None


def _cases(unmet, language):
    return "; ".join(f"{NAMES[language][name]} «{value}»" for name, value in unmet)


def leave_out_conflicts(manifests, declared):
    """The modules to order when a project lists methods that exclude each other.

    Two modules may publish the same output because each one is the method of another installation (the shading of an existing
    structure and the plane losses of a roof). A project that lists them all and declares its installation keeps only the ones
    whose method fits; two that both fit are still a conflict and are reported when the order is made,; when none fits, all are left out and the modules that need them are skipped with the usual reason Without a declared
    installation nothing is left out."""
    if not declared:
        return list(manifests)
    holders = {}
    for manifest in manifests:
        for name in manifest.publishes:
            holders.setdefault(name, []).append(manifest)
    fits = {m.id: not declared.unmet(m.installation.get(METHOD, {})) for m in manifests}
    out = set()
    for sharing in holders.values():
        if len(sharing) > 1:
            out.update(m.id for m in sharing if not fits[m.id])
    grown = True
    while grown:  # a module without a method that needs only what was left out would be skipped anyway
        grown = False
        for manifest in manifests:
            if manifest.id in out or fits[manifest.id]:
                continue
            if any(holders.get(name) and all(h.id in out for h in holders[name]) for name in manifest.requires):
                out.add(manifest.id)
                grown = True
    return [m for m in manifests if m.id not in out]


def skip_reason(manifest, installation, missing, language):
    """Why a module cannot run: no method for the installation, or a result nobody could calculate."""
    if installation:
        unmet = installation.unmet(manifest.installation.get(METHOD, {}))
        if unmet:
            return MESSAGES[language]["method"].format(cases=_cases(unmet, language))
    lacking = [name for name in manifest.requires if name in missing]
    sources = [f"{module} ({', '.join(n for n in lacking if missing[n] == module)})"
               for module in sorted({missing[name] for name in lacking})]
    return MESSAGES[language]["needs"].format(modules=", ".join(sources)) if sources else None


def wording_matter(manifest, installation, language):
    unmet = installation.unmet(manifest.installation.get(WORDING, {})) if installation else []
    return MESSAGES[language]["wording"].format(cases=_cases(unmet, language)) if unmet else None


def areas_matter(manifest, values, language):
    """Open when the user defined the areas and the method of the module does not read them."""
    defined = values.get(LAYOUT_FRAME, {}).get("user_defined")
    return MESSAGES[language]["areas"] if defined and manifest.reference_structure_only else None
