"""The solution council of a project: the stage of a simulation where its design is debated and decided.

The engine does not call any model. It writes the brief of the debate, records the proposal and the decision of the
user in the hidden folder of the project, and keeps a simulation as a draft until its proposal is accepted. Every
simulation has its own debate, and each one is more demanding than the previous: the demands of all earlier
proposals stay in force and a new proposal must add at least one.
"""
import operator
import re
from pathlib import Path

from pvharness.core.errors import CouncilError
from pvharness.core.hidden import INTERNAL, ensure_internal
from pvharness.core.storage import read_json, write_json

RECORD = "council.json"
NOT_HELD, PROPOSED, ACCEPTED, REJECTED = "not_held", "proposed", "accepted", "rejected"
DECISIONS = (ACCEPTED, REJECTED)
DEMANDS_HEADING = "## new demands"
PROBLEM_HEADING = "## problem"
IDENTIFYING = ("site.", "grid.country")  # published values that locate the project never leave it
CHECK = re.compile(r"\[check:\s*([A-Za-z0-9_.]+)\s*(<=|>=|==|<|>)\s*(-?\d+(?:\.\d+)?)\s*\]")
OPENING = "[check"
COMPARISONS = {"<=": operator.le, ">=": operator.ge, "==": operator.eq, "<": operator.lt, ">": operator.gt}
MET, NOT_MET, UNCHECKED = "met", "not met", "left to the debate"
INVALID = "check not understood"
FIT_OUTPUT, SELECTED_MODULE, ADOPTED_ORIENTATION = "fit.modules", "pv_module.id", "layout.configuration"
FIT_MEASURES = ("rows", "per_row", "count", "kwp", "projected_width_m", "row_step_m", "row_depth_m", "overhang_m",
                "length_use_pct")
SYNTHESIS_HEADINGS = ("known", "assumed", "missing data", "risks", "alternatives", "disagreements", "decision asked")
DISAGREEMENT_TAGS = ("[closed]", "[open]", "[strategic]")
NUMERIC_TOPIC = re.compile(r"P50|P90|DC/AC|production|kWp|kW", re.IGNORECASE)


def demands_of(summary):
    """The bullet lines under the heading of new demands."""
    found, inside = [], False
    for line in (text.strip() for text in summary.splitlines()):
        if line.startswith("#"):
            inside = line.lower() == DEMANDS_HEADING
        elif inside and line.startswith("- ") and line[2:].strip():
            found.append(line[2:].strip())
    return found


def problem_of(summary):
    """The text under the heading of the problem, or an empty string."""
    return _block(summary, PROBLEM_HEADING)[0]


def without_problem(summary):
    """The proposal as the user reads it after the problem."""
    return _block(summary, PROBLEM_HEADING)[1]


def _block(summary, heading):
    inside, block, rest = False, [], []
    for line in summary.strip().splitlines():
        if line.startswith("#"):
            inside = line.strip().lower() == heading
            if inside:
                continue
        (block if inside else rest).append(line)
    return "\n".join(block).strip(), "\n".join(rest).strip()


def missing_sections(summary):
    """The headings of the synthesis (``docs/council.md``) that a proposal does not carry."""
    present = {line.lstrip("#").strip().lower() for line in summary.splitlines() if line.startswith("#")}
    return [heading for heading in SYNTHESIS_HEADINGS if heading not in present]


def untagged_disagreements(summary):
    """Bullets under ``## Disagreements`` that are not tagged closed, open or strategic."""
    lines = _block(summary, "## disagreements")[0].splitlines()
    return [line[2:].strip() for line in map(str.strip, lines)
            if line.startswith("- ") and not line[2:].strip().lower().startswith(DISAGREEMENT_TAGS)]


def unchecked_numeric(demands):
    """Demands that speak of a published number but carry no ``[check: ...]`` marker."""
    return [d for d in demands if NUMERIC_TOPIC.search(d) and OPENING not in d.lower()]


def synthesis_warnings(summary):
    """Advice on the traceability of a proposal: it never blocks, the user reads it with the proposal."""
    return ([f"the synthesis lacks the section '{name}' (docs/council.md)" for name in missing_sections(summary)]
            + [f"disagreement without [closed], [open] or [strategic]: {text}"
               for text in untagged_disagreements(summary)])


def _key(demand):
    return " ".join(demand.lower().rstrip(".").split())


class Council:
    def __init__(self, project_directory):
        self.directory = Path(project_directory)
        self.path = self.directory / INTERNAL / RECORD

    def proposals(self):
        return read_json(self.path)["proposals"] if self.path.is_file() else []

    def current(self, system_type, simulation):
        """The latest proposal of one simulation for this kind of system."""
        matching = [p for p in self.proposals()
                    if p["system_type"] == system_type and p["simulation"] == simulation]
        return matching[-1] if matching else None

    def state(self, system_type, simulation):
        latest = self.current(system_type, simulation)
        return latest["status"] if latest else NOT_HELD

    def demands(self, system_type):
        """Every demand raised so far for this kind of system, oldest first."""
        found = {}
        for proposal in self.proposals():
            if proposal["system_type"] == system_type:
                for demand in proposal.get("demands", ()):
                    found.setdefault(_key(demand), demand)
        return list(found.values())

    def demands_in_force(self, system_type):
        """The demands of the proposals the user accepted for this kind of system, oldest first."""
        found = {}
        for proposal in self.proposals():
            if proposal["system_type"] == system_type and proposal["status"] == ACCEPTED:
                for demand in proposal.get("demands", ()):
                    found.setdefault(_key(demand), demand)
        return list(found.values())

    def propose(self, system_type, simulation, summary, date):
        summary = summary.strip()
        if not summary:
            raise CouncilError("the proposal is empty")
        if not problem_of(summary):
            raise CouncilError("the proposal needs a non-empty '## Problem' section stating the problem of this "
                               "exercise in a few sentences")
        if self.state(system_type, simulation) in (PROPOSED, ACCEPTED):
            raise CouncilError("this simulation already has a proposal waiting or accepted")
        proposals = self.proposals()
        if any(p["status"] == REJECTED and p["summary"] == summary for p in proposals):
            raise CouncilError("this proposal was already rejected: offer a different one")
        known = {_key(d) for d in self.demands(system_type)}
        demands = demands_of(summary)
        if not any(_key(d) not in known for d in demands):
            raise CouncilError("a proposal must be more demanding than the previous ones: add a bullet that is "
                               "not yet in force under the heading '## New demands'")
        entry = dict(id=len(proposals) + 1, system_type=system_type, simulation=simulation, date=date,
                     summary=summary, demands=demands, status=PROPOSED, reason="",
                     warnings=[f"demand on a number without a [check: ...] marker: {d}"
                               for d in unchecked_numeric(demands)] + synthesis_warnings(summary))
        self._save([*proposals, entry])
        return entry

    def decide(self, system_type, simulation, decision, reason=""):
        latest = self.current(system_type, simulation)
        if latest is None or latest["status"] != PROPOSED:
            raise CouncilError("no proposal is waiting for a decision")
        if decision not in DECISIONS:
            raise CouncilError(f"decision must be one of {', '.join(DECISIONS)}")
        if decision == REJECTED and not reason.strip():
            raise CouncilError("a rejection needs its reason, so the next debate can answer it")
        entry = dict(latest, status=decision, reason=reason.strip())
        self._save([entry if p["id"] == entry["id"] else p for p in self.proposals()])
        return entry

    def _save(self, proposals):
        ensure_internal(self.directory)
        write_json(self.path, dict(proposals=proposals))


def _published(name, exchange):
    """A published number, or a field of a published record named as ``output.name.field``."""
    for module in exchange["modules"]:
        for output in module["outputs"]:
            if name == output["name"]:
                return output["value"]
            if name.startswith(output["name"] + "."):
                value = output["value"]
                for field in name[len(output["name"]) + 1:].split("."):
                    value = value.get(field) if isinstance(value, dict) else None
                return value
    return None


def assess(demand, exchange):
    """Whether every ``[check: output operator number]`` of a demand is met by the published results."""
    checks = CHECK.findall(demand)
    if len(checks) != demand.lower().count(OPENING):
        return INVALID
    if not checks:
        return UNCHECKED
    for name, sign, limit in checks:
        value = _published(name, exchange)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not COMPARISONS[sign](value, float(limit)):
            return NOT_MET  # a demand on a result nobody published is not met
    return MET


def _results(exchange):
    """Published numbers and texts, including the plain fields of a record. Site values are left out."""
    for module in exchange["modules"]:
        for output in module["outputs"]:
            name, value, unit = output["name"], output["value"], output.get("unit", "")
            if name.startswith(IDENTIFYING):
                continue
            if isinstance(value, dict):
                for field, item in value.items():
                    if isinstance(item, str) and item:
                        yield f"- {name}.{field}: {item}"
            elif isinstance(value, (int, float, str)):
                yield f"- {name}: {value} {unit}".rstrip(" -")


def _selected_fit(exchange):
    """One short line with the measures of the fit of the selected module, in the orientation adopted."""
    values = {output["name"]: output["value"] for module in exchange["modules"] for output in module["outputs"]}
    fit = values.get(FIT_OUTPUT)
    chosen = (fit or {}).get(values.get(SELECTED_MODULE), {}).get(values.get(ADOPTED_ORIENTATION))
    if not isinstance(chosen, dict):
        return []
    shown = [f"{key}={chosen[key]:.6g}" for key in FIT_MEASURES
             if isinstance(chosen.get(key), (int, float)) and not isinstance(chosen[key], bool)]
    return [f"- fit of the selected module, adopted orientation: {', '.join(shown)}"] if shown else []


def brief(system_type, simulation, status, exchange, proposals, demands):
    """What the council must debate: demands in force, open matters, results and earlier proposals."""
    lines = ["# Brief for the solution council", "",
             "Remove names of people, companies, clients, sites and project identifiers before sharing it.", "",
             f"System type: {system_type}. Simulation: {simulation:03d}.", "",
             "This debate must be more demanding than the earlier ones: answer every demand in force and add at",
             "least one new one under the heading '## New demands'. State only what the data below or the stored",
             "knowledge supports; what is missing stays open.", "",
             f"## Demands in force ({len(demands)})", ""]
    lines += [f"- ({assess(demand, exchange)}) {demand}" for demand in demands] or ["- none: this is the first debate"]
    lines += ["", "## Open matters", ""]
    matters = [f"- {module}: {text}" for module, texts in status["blockers"].items() for text in texts]
    lines += matters or ["- none"]
    lines += ["", "## Results", ""]
    lines += list(_results(exchange)) + _selected_fit(exchange)
    lines += ["", "## Earlier proposals", ""]
    lines += [f"- simulation {p['simulation']:03d} [{p['status']}] {p['summary'].splitlines()[0]}"
              + (f" Reason: {p['reason']}" if p["reason"] else "") for p in proposals] or ["- none"]
    return "\n".join(lines) + "\n"
