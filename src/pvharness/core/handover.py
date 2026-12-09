"""One envelope with the design data another harness asks for. The request is a profile file, not code."""
from pvharness.contracts.envelope import Envelope, load_envelope
from pvharness.core.errors import ContractError, ProjectError
from pvharness.core.parameters import ParameterReader
from pvharness.core.storage import read_json, write_json

HANDOVER_MODULE = "design-handover"
HANDOVER_VERSION = "1.0.0"
FOLDER = "handoff"


def select(exchange, names, allow_synthetic=False, optional=(), may_omit=()):
    """The requested outputs of a complete exchange file, each validated against the contract.

    ``optional`` names go out when the project publishes them and are skipped otherwise (an installation without a wind
    study still has a handover).

    ``may_omit`` names stay in their place among ``names`` and go out when published, but their absence is no error (the
    electrical design of an installation without a method for it): the geometry is still handed over.

    Invented data is refused unless the caller declares the whole exercise fictitious (``allow_synthetic``).
    """
    if exchange.get("synthetic_data") and not allow_synthetic:
        raise ContractError("the data of this project is invented: it is not handed to another harness")
    published = {o.name: o for item in exchange["modules"] for o in load_envelope(item).outputs}
    missing = [name for name in names if name not in published and name not in may_omit]
    if missing:
        raise ContractError(f"nobody publishes: {', '.join(missing)}")
    return [published[name] for name in (*(n for n in names if n in published), *(n for n in optional if n in published))]


def read_exchange(project):
    """The exchange file of the last run; a project that was never run has none."""
    path = project.build_path / "exchange.json"
    if not path.is_file():
        raise ProjectError(f"{path}: run the project first")
    return read_json(path)


def write_handover(project, profile_path, allow_synthetic=False):
    """Writes ``.pvharness/build/handoff/<profile>.json`` from the last run of the project."""
    reader = ParameterReader(read_json(profile_path), "profile")
    exchange = read_exchange(project)
    outputs = select(exchange, reader.raw("outputs"), allow_synthetic, reader.raw("optional", []), reader.raw("may_omit", []))
    envelope = Envelope.create(project.discipline, project.id, HANDOVER_MODULE, HANDOVER_VERSION, outputs)
    return write_json(project.build_path / FOLDER / f"{reader.text('consumer')}.json", envelope.to_dict())
