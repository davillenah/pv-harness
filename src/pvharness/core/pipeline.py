"""Orchestration: resolve dependencies, run modules, apply design feedback and publish contracts."""
import datetime
import shutil
from dataclasses import dataclass, field

from pvharness.contracts.envelope import Envelope, changed_outputs, load_envelope
from pvharness.core import language, templating
from pvharness.core.errors import ContractError, DependencyError, FeedbackError
from pvharness.core.feedback import MAX_ITERATIONS, DesignLedger
from pvharness.core.localization import translate
from pvharness.core.publishing import publish
from pvharness.core.services import Services
from pvharness.core.storage import read_json, read_text, write_json, write_text

REPORT_FILE = "report.md"
RESULTS_FILE = "results.json"
OUTPUTS_FILE = "outputs.json"
EXCHANGE_FILE = "exchange.json"


@dataclass
class RunReport:
    module_id: str
    envelope: Envelope
    changed: tuple = ()
    warnings: list = field(default_factory=list)
    proposals: list = field(default_factory=list)
    published: list = field(default_factory=list)


def execution_order(manifests, available=()):
    """Topological order of the modules according to what they publish and require."""
    publishers = {}
    for manifest in manifests:
        for name in manifest.publishes:
            if name in publishers:
                raise DependencyError(f"output {name!r} is published by two modules")
            publishers[name] = manifest.id
    by_id = {m.id: m for m in manifests}
    ordered, visiting, done = [], set(), set()

    def visit(manifest):
        if manifest.id in done:
            return
        if manifest.id in visiting:
            raise DependencyError(f"circular dependency involving {manifest.id}")
        visiting.add(manifest.id)
        for name in manifest.requires:
            if name in publishers:
                visit(by_id[publishers[name]])
            elif name not in available:
                raise DependencyError(f"{manifest.id} requires {name!r}, which nobody publishes or imports")
        visiting.discard(manifest.id)
        done.add(manifest.id)
        ordered.append(manifest)

    for manifest in manifests:
        visit(manifest)
    return ordered


class Pipeline:
    """Runs the modules of a project. Dependencies are injected to keep it testable."""

    def __init__(self, project, registry, build_directory=None, draw_figures=True, transport=None,
                 report_language=language.DEFAULT):
        self.project = project
        self.registry = registry
        self.language = report_language
        default = report_language == language.DEFAULT
        self.build = build_directory or (project.build_path if default else project.build_path / report_language)
        self.draw_figures = draw_figures
        self.services = Services(project.directory / "cache", transport)

    def run(self):
        """Always the complete pipeline. Repeats while a module asks to change an earlier decision."""
        with language.use(self.language):
            return self._settle()

    def _settle(self):
        ledger = DesignLedger(self.project)
        before = self._previous_envelopes()
        for _ in range(MAX_ITERATIONS):
            reports = self._pass()
            changes = ledger.pending([(r.module_id, p) for r in reports for p in r.proposals])
            if not changes:
                return self._finish(reports, before)
            ledger.apply(changes, datetime.date.today().isoformat())
        raise FeedbackError(f"design did not settle after {MAX_ITERATIONS} iterations")

    def _manifests(self):
        return [self.registry.get(module_id) for module_id in self.project.modules]

    def _pass(self):
        values = self._imported_values()
        reports = []
        for manifest in execution_order(self._manifests(), values):
            report = self._run_module(manifest, values)
            values.update(report.envelope.values())
            reports.append(report)
        return reports

    def _previous_envelopes(self):
        paths = {m.id: self.build / m.id / OUTPUTS_FILE for m in self._manifests()}
        return {key: load_envelope(read_json(path)) for key, path in paths.items() if path.exists()}

    def _finish(self, reports, before):
        """Only a settled design is compared, published and exported."""
        for report in reports:
            manifest = self.registry.get(report.module_id)
            report.changed = changed_outputs(before.get(report.module_id), report.envelope)
            report.published = publish(self.project, report.module_id, self.build / report.module_id,
                                       manifest.template, self.language)
        self._write_exchange(reports)
        return reports

    def _imported_values(self):
        """Outputs published by other disciplines and listed in the project."""
        values = {}
        for path in self.project.imports:
            values.update(load_envelope(read_json(path)).values())
        return values

    def _run_module(self, manifest, available):
        module = manifest.create()
        parameters = module.acquire(module.parse(self._inputs(manifest.id)), self.services)
        results = module.compute(parameters, {name: available[name] for name in manifest.requires})
        outputs = module.outputs(parameters, results)
        published = tuple(sorted(o.name for o in outputs))
        if published != tuple(sorted(manifest.publishes)):
            raise ContractError(f"{manifest.id}: published outputs differ from the manifest: {published}")
        envelope = Envelope.create(self.project.discipline, self.project.id, manifest.id, manifest.version, outputs)

        target = self.build / manifest.id
        template = manifest.template_for(self.language)
        report = templating.render(read_text(template), module.markers(parameters, results))
        write_text(target / REPORT_FILE, report)
        write_json(target / RESULTS_FILE, module.serialize(parameters, results))
        write_json(target / OUTPUTS_FILE, envelope.to_dict())
        self._write_assets(manifest, module, parameters, results, target / "assets")
        return RunReport(manifest.id, envelope, warnings=module.warnings(parameters, results),
                         proposals=module.proposals(parameters, results))

    def _inputs(self, module_id):
        raw = read_json(self.project.inputs_path(module_id))
        if self.language == language.DEFAULT:
            return raw
        return translate(raw, read_json(self.project.translation_path(module_id, self.language)), module_id)

    def _write_assets(self, manifest, module, parameters, results, directory):
        directory.mkdir(parents=True, exist_ok=True)
        static = self.project.assets_path(manifest.id)
        if static.is_dir():
            shutil.copytree(static, directory, dirs_exist_ok=True)
        translated = self.project.translated_assets_path(manifest.id, self.language)
        if translated.is_dir():
            shutil.copytree(translated, directory, dirs_exist_ok=True)
        if self.draw_figures:
            module.figures(parameters, results, directory)

    def _write_exchange(self, reports):
        """Single exit point read by harnesses of other disciplines."""
        write_json(self.build / EXCHANGE_FILE, {
            "discipline": self.project.discipline, "project": self.project.id,
            "modules": [r.envelope.to_dict() for r in reports]})
