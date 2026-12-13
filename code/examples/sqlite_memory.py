"""Chapter 20: the memory tool (memory_20250818) backed by SQLite, one memory space per end user.

The memory tool is client-side: Claude asks for file operations under /memories, and this class runs them against
storage you own (here a SQLite table keyed by user). That is the difference from Managed Agents memory stores, which
Anthropic hosts. Plug it into the Tool Runner:

    import anthropic
    client = anthropic.Anthropic()
    memory = SQLiteMemoryTool("memory.sqlite3", user="customer-42")
    runner = client.beta.messages.tool_runner(model="claude-opus-5-5", max_tokens=1024, tools=[memory],
                                             messages=[{"role": "user", "content": "Remember I prefer e-mail."}])
    print(runner.until_done().content)

That call needs an API key; the class itself is tested offline (tests/test_sqlite_memory.py).
"""

from __future__ import annotations

import posixpath
import sqlite3

from anthropic.tools import BetaAbstractMemoryTool

ROOT = "/memories"
MAX_BYTES = 100_000  # our own cap per file, so one runaway write cannot fill the table


class MemoryPathError(ValueError):
    pass


def clean(path: str) -> str:
    """Path traversal protection: only paths inside /memories, normalised. '/memories/../etc' is refused."""
    norm = posixpath.normpath(path or "")
    if norm != ROOT and not norm.startswith(ROOT + "/"):
        raise MemoryPathError(f"Error: path must be inside {ROOT}: {path}")
    return norm


class SQLiteMemoryTool(BetaAbstractMemoryTool):
    def __init__(self, db: str, user: str):
        super().__init__()
        self.user = user  # the tenant boundary: one user's memory is never visible to another
        self.db = sqlite3.connect(db)
        self.db.execute("CREATE TABLE IF NOT EXISTS memory (user TEXT, path TEXT, body TEXT, PRIMARY KEY (user, path))")

    # helpers
    def _get(self, path: str) -> str | None:
        row = self.db.execute("SELECT body FROM memory WHERE user=? AND path=?", (self.user, path)).fetchone()
        return row[0] if row else None

    def _put(self, path: str, body: str) -> None:
        if len(body.encode()) > MAX_BYTES:
            raise MemoryPathError(f"Error: file larger than {MAX_BYTES} bytes")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO memory VALUES (?,?,?)", (self.user, path, body))

    def _children(self, path: str) -> list[str]:
        rows = self.db.execute("SELECT path FROM memory WHERE user=? AND path LIKE ? ORDER BY path",
                               (self.user, path.rstrip("/") + "/%")).fetchall()
        return [r[0] for r in rows]

    def execute(self, command):  # errors go back to Claude as text, never as a crash of the loop
        try:
            return super().execute(command)
        except MemoryPathError as error:
            return str(error)

    # the six commands
    def view(self, command):
        path = clean(command.path)
        body = self._get(path)
        if body is None:
            children = self._children(path)
            if not children and path != ROOT:
                return f"Error: {path} does not exist"
            listing = "\n".join(f"{len(self._get(c) or '')}\t{c}" for c in children)
            return f"Files in {path}:\n{listing}" if listing else f"{path} is empty"
        lines = body.splitlines()
        start, end = (command.view_range or [1, len(lines)])[:2]
        end = len(lines) if end == -1 else end
        return "\n".join(f"{i:6}\t{line}" for i, line in enumerate(lines[start - 1:end], start))

    def create(self, command):
        path = clean(command.path)
        self._put(path, command.file_text)
        return f"File created successfully at: {path}"

    def str_replace(self, command):
        path = clean(command.path)
        body = self._get(path)
        if body is None:
            return f"Error: {path} does not exist"
        if body.count(command.old_str) != 1:
            return f"Error: old_str must appear exactly once in {path} (found {body.count(command.old_str)})"
        self._put(path, body.replace(command.old_str, command.new_str))
        return f"The memory file {path} has been edited."

    def insert(self, command):
        path = clean(command.path)
        lines = (self._get(path) or "").splitlines()
        if not 0 <= command.insert_line <= len(lines):
            return f"Error: insert_line {command.insert_line} outside [0, {len(lines)}]"
        lines[command.insert_line:command.insert_line] = command.insert_text.rstrip("\n").splitlines()
        self._put(path, "\n".join(lines) + "\n")
        return f"Text inserted at line {command.insert_line} of {path}"

    def delete(self, command):
        path = clean(command.path)
        if path == ROOT:
            return "Error: cannot delete the memory root"
        with self.db:
            n = self.db.execute("DELETE FROM memory WHERE user=? AND (path=? OR path LIKE ?)",
                                (self.user, path, path + "/%")).rowcount
        return f"Successfully deleted {path}" if n else f"Error: {path} does not exist"

    def rename(self, command):
        old, new = clean(command.old_path), clean(command.new_path)
        body = self._get(old)
        if body is None:
            return f"Error: {old} does not exist"
        if self._get(new) is not None:
            return f"Error: {new} already exists"
        with self.db:
            self.db.execute("UPDATE memory SET path=? WHERE user=? AND path=?", (new, self.user, old))
        return f"Successfully renamed {old} to {new}"

    def clear_all_memory(self):
        with self.db:
            self.db.execute("DELETE FROM memory WHERE user=?", (self.user,))
        return "All memory cleared"
