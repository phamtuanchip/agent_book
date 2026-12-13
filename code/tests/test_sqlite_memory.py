"""Chapter 20: the SQLite memory tool, driven the way the Tool Runner drives it (tool.call(input_dict))."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

try:
    from sqlite_memory import SQLiteMemoryTool
except ImportError:  # anthropic not installed
    SQLiteMemoryTool = None


@unittest.skipIf(SQLiteMemoryTool is None, "needs the anthropic package")
class SQLiteMemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.tmp.name) / "m.sqlite3")
        self.alice = SQLiteMemoryTool(self.db, user="alice")

    def tearDown(self):
        self.tmp.cleanup()

    def test_tool_definition(self):
        self.assertEqual(self.alice.to_dict(), {"type": "memory_20250818", "name": "memory"})

    def test_create_view_edit_insert_rename_delete(self):
        call = self.alice.call
        self.assertIn("created", call({"command": "create", "path": "/memories/prefs.md",
                                       "file_text": "- contact: phone\n"}))
        self.assertIn("edited", call({"command": "str_replace", "path": "/memories/prefs.md",
                                      "old_str": "phone", "new_str": "e-mail"}))
        call({"command": "insert", "path": "/memories/prefs.md", "insert_line": 0, "insert_text": "# Prefs\n"})
        self.assertIn("2\t- contact: e-mail", call({"command": "view", "path": "/memories/prefs.md"}))
        self.assertIn("/memories/prefs.md", call({"command": "view", "path": "/memories"}))
        self.assertIn("renamed", call({"command": "rename", "old_path": "/memories/prefs.md",
                                       "new_path": "/memories/archive/prefs.md"}))
        self.assertIn("deleted", call({"command": "delete", "path": "/memories/archive"}))
        self.assertIn("empty", call({"command": "view", "path": "/memories"}))

    def test_path_traversal_refused(self):
        for bad in ("/memories/../etc/passwd", "/etc/passwd", "memories/x", "/memoriesX/a"):
            out = self.alice.call({"command": "create", "path": bad, "file_text": "x"})
            self.assertTrue(out.startswith("Error"), bad)

    def test_users_are_isolated(self):
        self.alice.call({"command": "create", "path": "/memories/secret.md", "file_text": "alice only"})
        bob = SQLiteMemoryTool(self.db, user="bob")
        self.assertIn("empty", bob.call({"command": "view", "path": "/memories"}))
        self.assertIn("does not exist", bob.call({"command": "view", "path": "/memories/secret.md"}))

    def test_ambiguous_replace_refused(self):
        self.alice.call({"command": "create", "path": "/memories/a.md", "file_text": "x x"})
        self.assertIn("exactly once", self.alice.call({"command": "str_replace", "path": "/memories/a.md",
                                                        "old_str": "x", "new_str": "y"}))


if __name__ == "__main__":
    unittest.main()
