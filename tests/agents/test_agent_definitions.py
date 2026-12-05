"""Structural and golden tests of the agent definitions.

They check what is deterministic: frontmatter, permissions and mandatory rules. They cannot
test the judgement of a model.
"""
import json
import re
import unittest

from tests.support import GOLDEN, ROOT

AGENTS = ROOT / ".claude" / "agents"
WRITE_TOOLS = {"Write", "Edit", "Bash", "NotebookEdit", "Agent"}


def load_agents():
    agents = {}
    for path in sorted(AGENTS.rglob("*.md")):
        match = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(encoding="utf-8").replace("\r\n", "\n"), re.S)
        if not match:
            raise AssertionError(f"{path.name}: missing frontmatter")
        meta = dict(line.split(": ", 1) for line in match.group(1).split("\n"))
        meta["tools"] = [t.strip() for t in meta["tools"].split(",")]
        agents[meta["name"]] = {"team": path.parent.name, "meta": meta, "body": match.group(2), "file": path.stem}
    return agents


class AgentDefinitionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.agents = load_agents()

    def test_roster_matches_golden(self):
        roster = {name: {"team": a["team"], "tools": a["meta"]["tools"], "model": a["meta"].get("model"),
                         "effort": a["meta"].get("effort")} for name, a in self.agents.items()}
        self.assertEqual(roster, json.loads((GOLDEN / "agents.json").read_text(encoding="utf-8")))

    def test_file_name_matches_agent_name(self):
        for name, agent in self.agents.items():
            self.assertEqual(agent["file"], name)

    def test_every_agent_is_bound_to_the_common_rules(self):
        for name, agent in self.agents.items():
            with self.subTest(agent=name):
                self.assertIn("CLAUDE.md", agent["body"])

    def test_referenced_documents_exist(self):
        for name, agent in self.agents.items():
            for reference in re.findall(r"`((?:docs|knowledge)/[\w.-]+)`", agent["body"]):
                with self.subTest(agent=name, reference=reference):
                    self.assertTrue((ROOT / reference).is_file())

    def test_auditor_and_researcher_cannot_modify_anything(self):
        for name in ("auditor", "researcher"):
            self.assertFalse(WRITE_TOOLS & set(self.agents[name]["meta"]["tools"]), name)

    def test_researcher_is_low_cost_and_limited(self):
        meta = self.agents["researcher"]["meta"]
        self.assertEqual((meta["model"], meta["effort"]), ("haiku", "low"))
        self.assertIn("at most 2 `researcher`", self.agents["discipline-expert"]["body"])

    def test_agents_that_search_protect_private_data(self):
        for name in ("discipline-expert", "researcher"):
            self.assertIn("Never put names of people", self.agents[name]["body"])


if __name__ == "__main__":
    unittest.main()
