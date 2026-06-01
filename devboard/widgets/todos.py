"""Widget todos interactif.

PHASE 4/5 du PLAN.md. Persistance via services/todo_store.TodoStore.

can_focus = True pour recevoir les événements clavier.
Curseur interne (_selected_idx) déplacé par ↑/↓.

Touches (quand le widget a le focus) :
  - ↑ / ↓       : naviguer
  - space/enter  : cocher/décocher la ligne sélectionnée
  - d            : supprimer la ligne sélectionnée
L'ajout se fait via l'action globale `a` de l'app (ouvre un Input).

Phase 5 : toutes les opérations store sont wrappées → erreur disque = notification,
jamais de crash de l'app.
"""

from __future__ import annotations

from pathlib import Path

from textual.widgets import Static

from devboard.services.todo_store import TodoStore


class TodosWidget(Static):
    """Panneau todos avec navigation au clavier et persistance JSON."""

    can_focus = True

    BINDINGS = [
        ("up",    "cursor_up",   ""),
        ("down",  "cursor_down", ""),
        ("space", "toggle",      "Cocher"),
        ("enter", "toggle",      "Cocher"),
        ("d",     "delete",      "Supprimer"),
    ]

    def __init__(self, todos_path: str | Path, **kwargs) -> None:
        """todos_path : chemin du fichier JSON (issu de la config)."""
        super().__init__(**kwargs)
        self._store = TodoStore(todos_path)
        self._selected_idx = 0

    def on_mount(self) -> None:
        """Affiche les todos au démarrage."""
        self.border_title = "✅  Todos"
        self.refresh_data()

    # ── Affichage ────────────────────────────────────────────────────────────

    def refresh_data(self) -> None:
        """Recharge la liste depuis TodoStore et réaffiche."""
        try:
            todos = self._store.list()
        except Exception as exc:
            self.update(f"[red]Erreur lecture todos[/red]\n[dim]{exc}[/dim]")
            return

        if not todos:
            self._selected_idx = 0
            self.update(
                "[dim]Aucun todo.\n\n"
                "Appuie sur [bold]a[/bold] pour en ajouter.[/dim]"
            )
            return

        # Clamp l'index de sélection
        self._selected_idx = max(0, min(self._selected_idx, len(todos) - 1))

        lines: list[str] = []
        for i, todo in enumerate(todos):
            done = todo["done"]
            check = "[green]✓[/green]" if done else "[dim]○[/dim]"
            text = todo["text"]
            # Tronquer les textes longs pour terminal étroit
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
            f"[dim]{done_count}/{len(todos)} · ↑↓ · espace ✓ · d ✗[/dim]",
        ]
        self.update("\n".join(lines))

    # ── Actions CRUD ─────────────────────────────────────────────────────────

    def add_todo(self, text: str) -> None:
        """Ajoute un todo via le store puis rafraîchit l'affichage."""
        try:
            self._store.add(text)
            self._selected_idx = len(self._store.list()) - 1
            self.refresh_data()
        except Exception as exc:
            self.app.notify(
                f"Erreur : impossible d'ajouter le todo ({exc})",
                title="devboard",
                severity="error",
            )

    def action_toggle(self) -> None:
        """Coche/décoche le todo sélectionné."""
        try:
            todos = self._store.list()
            if not todos:
                return
            idx = min(self._selected_idx, len(todos) - 1)
            self._store.toggle(todos[idx]["id"])
            self.refresh_data()
        except Exception as exc:
            self.app.notify(
                f"Erreur toggle ({exc})",
                title="devboard",
                severity="error",
            )

    def action_delete(self) -> None:
        """Supprime le todo sélectionné."""
        try:
            todos = self._store.list()
            if not todos:
                return
            idx = min(self._selected_idx, len(todos) - 1)
            self._store.remove(todos[idx]["id"])
            self._selected_idx = max(0, idx - 1)
            self.refresh_data()
        except Exception as exc:
            self.app.notify(
                f"Erreur suppression ({exc})",
                title="devboard",
                severity="error",
            )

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
            pass  # Navigation silencieuse en cas d'erreur disque
