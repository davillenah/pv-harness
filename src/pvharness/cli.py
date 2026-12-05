"""Command line interface."""
import argparse
import datetime
import sys
from pathlib import Path

from pvharness.contracts.envelope import load_envelope
from pvharness.core.errors import HarnessError
from pvharness.core.handover import write_handover
from pvharness.core.language import DEFAULT, LANGUAGES
from pvharness.core.pipeline import Pipeline
from pvharness.core.project import Project
from pvharness.core.registry import Registry
from pvharness.core.schema import infer
from pvharness.core.services import OfflineTransport
from pvharness.core.storage import read_json, write_json
from pvharness.knowledge.repository import STATUSES, KnowledgeBase

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_KNOWLEDGE = ROOT / "knowledge" / "research.json"
PROFILES = ROOT / "handoffs"
INPUT_SCHEMAS = ROOT / "schemas" / "inputs"


def build_parser():
    parser = argparse.ArgumentParser(prog="pvharness", description="PV engineering harness")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("modules", help="list the available modules")
    run = commands.add_parser("run", help="run every module of a project")
    run.add_argument("project", help="project directory")
    run.add_argument("--no-figures", action="store_true")
    run.add_argument("--offline", action="store_true", help="use only cached external data")
    run.add_argument("--lang", default=DEFAULT, choices=sorted(LANGUAGES), help="report language")
    handoff = commands.add_parser("handoff", help="write the design data requested by another harness")
    handoff.add_argument("project", help="project directory, already run")
    handoff.add_argument("--profile", required=True, help="name of a file in handoffs/")
    schemas = commands.add_parser("schemas", help="regenerate the input schemas from a project")
    schemas.add_argument("project", help="project directory")
    check = commands.add_parser("validate", help="validate an exchange envelope or exchange file")
    check.add_argument("file")
    knowledge = commands.add_parser("knowledge", help="research knowledge base")
    knowledge.add_argument("--file", default=str(DEFAULT_KNOWLEDGE))
    actions = knowledge.add_subparsers(dest="action", required=True)
    actions.add_parser("search").add_argument("query")
    add = actions.add_parser("add")
    for name in ("topic", "question", "finding"):
        add.add_argument(f"--{name}", required=True)
    add.add_argument("--status", required=True, choices=STATUSES)
    add.add_argument("--source", action="append", default=[])
    return parser


def _modules(_arguments):
    registry = Registry.discover()
    for module_id in registry.ids():
        manifest = registry.get(module_id)
        print(f"{manifest.id} {manifest.version} - {manifest.title}")


def _run(arguments):
    project = Project.load(arguments.project)
    registry = Registry.discover(*project.plugin_directories)
    transport = OfflineTransport() if arguments.offline else None
    pipeline = Pipeline(project, registry, draw_figures=not arguments.no_figures, transport=transport,
                        report_language=arguments.lang)
    for report in pipeline.run():
        print(f"[ok] {report.module_id}: {len(report.envelope.outputs)} outputs")
        if report.changed:
            print("     changed since last run: " + ", ".join(report.changed))
        for warning in report.warnings:
            print("     WARNING: " + warning)
        for path in report.published:
            print(f"     published: {path}")
    print(f"Build directory: {project.build_path}")


def _handoff(arguments):
    project = Project.load(arguments.project)
    print(f"written: {write_handover(project, PROFILES / f'{arguments.profile}.json')}")


def _schemas(arguments):
    project = Project.load(arguments.project)
    for module_id in project.modules:
        schema = infer(read_json(project.inputs_path(module_id)))
        write_json(INPUT_SCHEMAS / f"{module_id}.schema.json", dict(title=f"Inputs of {module_id}", **schema))
    print(f"written: {len(project.modules)} schemas in {INPUT_SCHEMAS}")


def _validate(arguments):
    data = read_json(arguments.file)
    envelopes = [load_envelope(item) for item in data.get("modules", [data])]
    print(f"valid: {len(envelopes)} envelope(s)")


def _knowledge(arguments):
    base = KnowledgeBase(arguments.file)
    if arguments.action == "search":
        for entry in base.search(arguments.query):
            print(f"{entry.id} [{entry.status}] {entry.question}\n    {entry.finding}")
            for source in entry.sources:
                print(f"    {source}")
    else:
        entry = base.add(datetime.date.today().isoformat(), arguments.topic, arguments.question,
                         arguments.finding, arguments.status, arguments.source)
        print(f"saved {entry.id}")


HANDLERS = {"modules": _modules, "run": _run, "handoff": _handoff, "schemas": _schemas, "validate": _validate, "knowledge": _knowledge}


def main(argv=None):
    arguments = build_parser().parse_args(argv)
    try:
        HANDLERS[arguments.command](arguments)
    except HarnessError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
