"""A memo calculated by several parts: each part keeps its own method, criteria and wording.

The parts run in order and each one reads what the earlier ones publish, so the values are those the parts would give
alone. The composite reads one inputs file with a section per part, prefixes the markers of each part so that one
template can quote all of them, and joins their outputs, figures, proposals, open matters and warnings. An optional
part runs only when its section is given; the memo then fills the markers of the absent part (``absent_markers``).
The engine knows no concrete module: a module subclasses ``CompositeModule`` and lists its ``PARTS``.
"""
from dataclasses import dataclass

from pvharness.core.errors import ParameterError
from pvharness.core.module import Module


@dataclass(frozen=True)
class Part:
    name: str  # the section of the inputs and of the calculation record
    prefix: str  # of the markers of the part in the template
    module: Module
    optional: bool = False  # runs only when its section is given


@dataclass(frozen=True)
class Parameters:
    parts: dict  # part name -> parameters of the part, for the parts that run


@dataclass(frozen=True)
class Solved:
    parameters: object
    results: object
    outputs: tuple


@dataclass(frozen=True)
class Results:
    parts: dict  # part name -> Solved, for the parts that ran
    available: dict  # every value the memo could read: its requirements and what its parts published

    def of(self, name):
        return self.parts[name]

    def has(self, name):
        return name in self.parts


class CompositeModule(Module):
    ID = ""  # the module id, for the messages
    PARTS = ()

    def _sections(self, raw):
        names = [part.name for part in self.PARTS]
        unknown = sorted(set(raw) - set(names))
        if unknown:
            raise ParameterError(f"{self.ID}: unknown sections {', '.join(unknown)}; use {', '.join(names)}")
        for part in self.PARTS:
            given = raw.get(part.name)
            if (given is not None or not part.optional) and not isinstance(given, dict):
                raise ParameterError(f"{self.ID}: give the section {part.name!r} as an object")
        return raw

    def parse(self, raw):
        sections = self._sections(raw)
        return Parameters({part.name: part.module.parse(sections[part.name]) for part in self.PARTS
                           if part.name in sections})

    def before(self, part, p, available):
        """Hook: check that what a part needs is available before it runs."""

    def compute(self, p, requirements):
        available, solved = dict(requirements), {}
        for part in self.PARTS:  # each part reads what the earlier parts publish
            if part.name not in p.parts:
                continue
            self.before(part, p, available)
            parameters = p.parts[part.name]
            results = part.module.compute(parameters, available)
            outputs = tuple(part.module.outputs(parameters, results))
            available.update({output.name: output.value for output in outputs})
            solved[part.name] = Solved(parameters, results, outputs)
        return Results(solved, available)

    def _each(self, results, step):
        return [(part, step(part.module, results.of(part.name))) for part in self.PARTS if results.has(part.name)]

    def outputs(self, p, results):
        return [output for part, _ in self._each(results, lambda m, s: None) for output in results.of(part.name).outputs]

    def part_markers(self, results):
        found = {}
        for part, markers in self._each(results, lambda m, s: m.markers(s.parameters, s.results)):
            found.update({part.prefix + name: value for name, value in markers.items()})
        for part in self.PARTS:
            if not results.has(part.name):
                found.update({part.prefix + name: value for name, value in self.absent_markers(part, results).items()})
        return found

    def absent_markers(self, part, results):
        """Markers of an optional part that did not run."""
        return {}

    def memo_markers(self, p, results, found):
        """Markers of the memo as a whole, given those of its parts."""
        return {}

    def markers(self, p, results):
        found = self.part_markers(results)
        return {**found, **self.memo_markers(p, results, found)}

    def serialize(self, p, results):
        return {part.name: record for part, record in
                self._each(results, lambda m, s: m.serialize(s.parameters, s.results))}

    def memo_figures(self, p, results, directory):
        """Figures of the memo as a whole."""
        return []

    def figures(self, p, results, directory):
        found = [path for _, paths in self._each(results, lambda m, s: m.figures(s.parameters, s.results, directory))
                 for path in paths]
        return found + list(self.memo_figures(p, results, directory))

    def proposals(self, p, results):
        return [item for _, items in self._each(results, lambda m, s: m.proposals(s.parameters, s.results))
                for item in items]

    def memo_blockers(self, p, results):
        """Open matters of the memo as a whole."""
        return []

    def blockers(self, p, results):
        found = [item for _, items in self._each(results, lambda m, s: m.blockers(s.parameters, s.results))
                 for item in items]
        return found + list(self.memo_blockers(p, results))

    def warnings(self, p, results):
        return [f"{part.name}: {item}" for part, items in
                self._each(results, lambda m, s: m.warnings(s.parameters, s.results)) for item in items]
