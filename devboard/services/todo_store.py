"""Local todo storage backed by a JSON file (CRUD, atomic writes).

Todo format:
    {"id": int, "text": str, "done": bool, "created": "<ISO8601>"}

Atomic persistence: write to a temp file then os.replace().
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


class TodoStore:
    """Manages a todo list persisted as JSON."""

    def __init__(self, path: str | Path) -> None:
        """Initialise the store.

        path: JSON file path (expanduser applied). Creates the parent directory
        if needed. If the file does not exist the list starts empty.
        """
        self._path = Path(path).expanduser()
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def list(self) -> list[dict]:
        """Return the todo list loaded from disk."""
        if not self._path.exists():
            return []
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def add(self, text: str) -> dict:
        """Add a todo (auto-incremented id, done=False, created=now ISO). Returns the new todo."""
        todos = self.list()
        next_id = max((t["id"] for t in todos), default=0) + 1
        todo: dict = {
            "id": next_id,
            "text": text,
            "done": False,
            "created": datetime.now(timezone.utc).isoformat(),
        }
        todos.append(todo)
        self._save(todos)
        return todo

    def toggle(self, todo_id: int) -> None:
        """Flip the `done` field of the given id. No-op if not found."""
        todos = self.list()
        for todo in todos:
            if todo["id"] == todo_id:
                todo["done"] = not todo["done"]
                self._save(todos)
                return

    def remove(self, todo_id: int) -> None:
        """Delete the todo with the given id. No-op if not found."""
        todos = self.list()
        filtered = [t for t in todos if t["id"] != todo_id]
        if len(filtered) != len(todos):
            self._save(filtered)

    def _save(self, todos: list[dict]) -> None:
        """Atomic write: temp file + os.replace()."""
        dir_ = self._path.parent
        fd, tmp = tempfile.mkstemp(dir=dir_, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(todos, fh, ensure_ascii=False, indent=2)
            os.replace(tmp, self._path)
        except Exception:
            # Clean up the temp file on error
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
