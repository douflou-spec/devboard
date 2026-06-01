"""Stockage des todos sur fichier JSON (CRUD, persistance atomique).

PHASE 2 du PLAN.md. Testé par tests/test_todo_store.py (Phase 6).

Format d'un todo :
    {"id": int, "text": str, "done": bool, "created": "<ISO8601>"}

Persistance atomique : écrire dans un fichier temporaire puis os.replace().
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


class TodoStore:
    """Gère une liste de todos persistée en JSON."""

    def __init__(self, path: str | Path) -> None:
        """Initialise le store.

        path : chemin du fichier JSON (expanduser appliqué). Crée le fichier
        parent si nécessaire. Si le fichier n'existe pas, la liste est vide.
        """
        self._path = Path(path).expanduser()
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def list(self) -> list[dict]:
        """Retourne la liste des todos (chargée depuis le disque)."""
        if not self._path.exists():
            return []
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def add(self, text: str) -> dict:
        """Ajoute un todo (id auto-incrémenté, done=False, created=now ISO). Retourne le todo créé."""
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
        """Inverse le champ `done` du todo d'id donné. No-op si introuvable."""
        todos = self.list()
        for todo in todos:
            if todo["id"] == todo_id:
                todo["done"] = not todo["done"]
                self._save(todos)
                return

    def remove(self, todo_id: int) -> None:
        """Supprime le todo d'id donné. No-op si introuvable."""
        todos = self.list()
        filtered = [t for t in todos if t["id"] != todo_id]
        if len(filtered) != len(todos):
            self._save(filtered)

    def _save(self, todos: list[dict]) -> None:
        """Écriture atomique : fichier temporaire + os.replace()."""
        dir_ = self._path.parent
        fd, tmp = tempfile.mkstemp(dir=dir_, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(todos, fh, ensure_ascii=False, indent=2)
            os.replace(tmp, self._path)
        except Exception:
            # Nettoyage du fichier temporaire en cas d'erreur
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
