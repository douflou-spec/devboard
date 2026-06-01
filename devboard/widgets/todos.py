"""Interactive todos widget.

PHASE 4/5. Persistence via services/todo_store.TodoStore.

can_focus = True to receive keyboard events.
Internal cursor (_selected_idx) moved by ↑/↓.

Keys (when this widget is focused):
  - ↑ / ↓       : navigate
  - space/enter  : toggle selected todo
  - d            : delete selected todo
Adding is done via the global `a` binding in the app (opens an Input modal).
"""

from __future__ import annotations

from pathlib import Path

from textual.widgets import Static

from devboard.services.todo_store import TodoStore


class TodosWidget(Static):
    """Todos panel with keyboard navigation and JSON persistence."""

    can_focus = True

    BINDINGS = [
        ("up",    "cursor_up",   ""),
        ("down",  "cursor_down", ""),
        ("space", "toggle",      "Check"),
        ("enter", "toggle",      "Check"),
        ("d",     "delete",      "Delete"),
    ]

    def __init__(self, todos_path: str | Path, **kwargs) -> None:
        super().__init__(**kwargs)
        self._store = TodoStore(todos_path)
        self._selected_idx = 0

    def on_mount(self) -> None:
        self.border_title = "✅  Todos"
        self.refresh_data()

    # ── Display ──────────────────────────────────────────────────────────────

    def refresh_data(self) -> None:
        """Reload from TodoStore and redisplay."""
        try:
            todos = self._store.list()
        except Exception as exc:
            self.update(f"[red]Error reading todos[/red]\n[dim]{exc}[/dim]")
            return

        if not todos:
            self._selected_idx = 0
            self.update(
                "[dim]No todos yet.\n\n"
                "Press [bold]a[/bold] to add one.[/dim]"
            )
            return

        self._selected_idx = max(0, min(self._selected_idx, len(todos) - 1))

        lines: list[str] = []
        for i, todo in enumerate(todos):
            done = todo["done"]
            check = "[green]✓[/green]" if done else "[dim]○[/dim]"
            text = todo["text"]
            if len(text) > 32:
                text = text[:31] + "…"
            styled_text = f"[dim strike]{text}[/dim strike]" if done else text

            if i == self._selected_idx:
                lines.append(f"[bold]▶ {check}  {styled_text}[/bold]")
            else:
                lines.append(f"  {check}  {styled_text}")

        done_count = sum(1 for t in todos if t["done"])
        lines += [
            "",
            f"[dim]{done_count}/{len(todos)} · ↑↓ · space ✓ · d ✗[/dim]",
        ]
        self.update("\n".join(lines))

    # ── CRUD actions ─────────────────────────────────────────────────────────

    def add_todo(self, text: str) -> None:
        try:
            self._store.add(text)
            self._selected_idx = len(self._store.list()) - 1
            self.refresh_data()
        except Exception as exc:
            self.app.notify(
                f"Error: could not add todo ({exc})",
                title="devboard",
                severity="error",
            )

    def action_toggle(self) -> None:
        try:
            todos = self._store.list()
            if not todos:
                return
            idx = min(self._selected_idx, len(todos) - 1)
            self._store.toggle(todos[idx]["id"])
            self.refresh_data()
        except Exception as exc:
            self.app.notify(f"Toggle error ({exc})", title="devboard", severity="error")

    def action_delete(self) -> None:
        try:
            todos = self._store.list()
            if not todos:
                return
            idx = min(self._selected_idx, len(todos) - 1)
            self._store.remove(todos[idx]["id"])
            self._selected_idx = max(0, idx - 1)
            self.refresh_data()
        except Exception as exc:
            self.app.notify(f"Delete error ({exc})", title="devboard", severity="error")

    def action_cursor_up(self) -> None:
        self._selected_idx = max(0, self._selected_idx - 1)
        self.refresh_data()

    def action_cursor_down(self) -> None:
        try:
            todos = self._store.list()
            if todos:
                self._selected_idx = min(len(todos) - 1, self._selected_idx + 1)
                self.refresh_data()
        except Exception:
            pass
