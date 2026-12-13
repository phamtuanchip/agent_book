"""Tests for the starter agents (Chapter 3) and the release-notes skill (Chapter 5). Offline."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
AGENTS = CODE / "agents"
SKILL = CODE / "skills" / "release-notes"

# Tools these agents may name; checked against the subagent docs' tool list when the book was written.
KNOWN_TOOLS = {"Read", "Grep", "Glob", "Bash", "Edit", "Write", "WebFetch", "WebSearch"}
READ_ONLY = {"reviewer", "researcher"}


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.+)", text, re.S)
    assert match, f"{path.name}: no frontmatter"
    fields = dict(line.split(":", 1) for line in match[1].splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in fields.items()} | {"_body": match[2].strip()}


class AgentsTest(unittest.TestCase):
    def test_each_agent_is_valid(self):
        files = sorted(AGENTS.glob("*.md"))
        self.assertEqual([f.stem for f in files], ["doc-writer", "researcher", "reviewer", "test-runner"])
        for path in files:
            with self.subTest(agent=path.stem):
                meta = frontmatter(path)
                self.assertEqual(meta["name"], path.stem)
                self.assertNotIn(":", meta["name"])                     # reserved for plugin-scoped names
                self.assertGreater(len(meta["description"]), 40)       # Claude delegates on this text
                tools = {t.strip() for t in meta["tools"].split(",")}
                self.assertTrue(tools <= KNOWN_TOOLS, tools - KNOWN_TOOLS)
                self.assertIn(meta.get("model"), {"sonnet", "haiku", "opus", "fable", "inherit"})
                self.assertTrue(meta["_body"])
                if path.stem in READ_ONLY:
                    self.assertFalse(tools & {"Edit", "Write", "Bash"}, "read-only agent can change things")


class ReleaseNotesSkillTest(unittest.TestCase):
    def git(self, *args):
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, env=env)

    def commit(self, subject):
        self.git("commit", "--allow-empty", "-q", "-m", subject)

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SKILL / "scripts" / "collect_commits.py"), *args],
                              cwd=self.repo, capture_output=True, text=True)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        self.git("init", "-q")

    def tearDown(self):
        self.tmp.cleanup()

    def test_groups_commits_since_last_tag(self):
        self.commit("feat: old feature")
        self.git("tag", "v1.0.0")
        self.commit("feat(api): add export")
        self.commit("fix: handle empty input")
        self.commit("feat!: drop python 3.8")
        self.commit("update readme")
        out = self.run_script().stdout
        self.assertIn("Changes since v1.0.0:", out)
        self.assertNotIn("old feature", out)
        for section, text in [("## Breaking changes", "drop python 3.8"), ("## Features", "add export"),
                              ("## Fixes", "handle empty input"), ("## Other", "update readme")]:
            self.assertIn(section, out)
            self.assertIn(text, out)

    def test_nothing_to_release_and_bad_ref(self):
        self.commit("feat: one")
        self.git("tag", "v1")
        self.assertIn("(no commits)", self.run_script().stdout)
        self.assertEqual(self.run_script("no-such-ref").returncode, 1)

    def test_skill_file_points_at_the_script(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("name: release-notes", text)
        self.assertIn("${CLAUDE_SKILL_DIR}/scripts/collect_commits.py", text)


if __name__ == "__main__":
    unittest.main()
