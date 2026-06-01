"""Application Textual principale + layout 2x2.

PHASE 4/5 du PLAN.md — widgets réels branchés sur les services.

Bindings : q=quitter, r=rafraîchir tout, a=ajouter un todo.
Point d'entrée du script `devboard` -> main().
"""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Grid, Vertical
from textual.screen import ModalScreen
from textual.widgets import Footer, Header, Input, Label

from devboard.config import load_config
from devboard.widgets.calendar import CalendarWidget
from devboard.widgets.gitactivity import GitActivityWidget
from devboard.widgets.todos import TodosWidget
from devboard.widgets.weather import WeatherWidget


# ── Modal d'ajout de todo ─────────────────────────────────────────────────────


class AddTodoModal(ModalScreen):
    """Fenêtre modale de saisie d'un nouveau todo."""

    BINDINGS = [("escape", "cancel", "Annuler")]

    DEFAULT_CSS = """
    AddTodoModal {
        align: center middle;
    }
    #modal-box {
        width: 60;
        height: auto;
        border: round $primary;
        background: $surface;
        padding: 1 2;
    }
    #modal-label {
        margin-bottom: 1;
        color: $text;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="modal-box"):
            yield Label("✅  Nouveau todo :", id="modal-label")
            yield Input(placeholder="Décris ta tâche…", id="todo-input")

    def on_mount(self) -> None:
        self.query_one("#todo-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Valide la saisie (Enter)."""
        value = event.value.strip()
        self.dismiss(value if value else None)

    def action_cancel(self) -> None:
        """Annule et ferme la modale (Escape)."""
        self.dismiss(None)


# ── Application principale ────────────────────────────────────────────────────


class DevBoardApp(App):
    """Dashboard TUI : météo, agenda, todos, activité git."""

    CSS_PATH = "styles/app.tcss"
    TITLE = "devboard"
    SUB_TITLE = "Developer Dashboard"

    BINDINGS = [
        ("q", "quit",        "Quitter"),
        ("r", "refresh_all", "Rafraîchir"),
        ("a", "add_todo",    "Ajouter todo"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._config = load_config()

    def compose(self) -> ComposeResult:
        """Header + Grid 2×2 (4 widgets réels) + Footer."""
        yield Header(show_clock=True)
        with Grid(id="dashboard"):
            yield WeatherWidget(
                city=self._config.city,
                id="weather-panel",
                classes="panel",
            )
            yield CalendarWidget(id="calendar-panel", classes="panel")
            yield TodosWidget(
                todos_path=self._config.todos_path,
                id="todos-panel",
                classes="panel",
            )
            yield GitActivityWidget(id="git-panel", classes="panel")
        yield Footer()

    # ── Actions ──────────────────────────────────────────────────────────────

    def action_refresh_all(self) -> None:
        """Rafraîchit les 4 panneaux. Robuste : un widget absent ne crash pas."""
        try:
            self.query_one(WeatherWidget)._trigger_refresh()
        except Exception:
            pass
        for widget_type in (CalendarWidget, TodosWidget, GitActivityWidget):
            try:
                self.query_one(widget_type).refresh_data()  # type: ignore[union-attr]
            except Exception:
                pass
        self.notify("Rafraîchissement en cours…", title="devboard")

    def action_add_todo(self) -> None:
        """Ouvre la modale de saisie et ajoute le todo si confirmé."""

        def _on_result(text: str | None) -> None:
            if text:
                self.query_one(TodosWidget).add_todo(text)
                self.notify(f'Todo ajouté : "{text}"', title="devboard")

        self.push_screen(AddTodoModal(), _on_result)


# ── Point d'entrée ────────────────────────────────────────────────────────────


def main() -> None:
    """Point d'entrée console (`devboard`).

    Phase 5 : erreurs de config catchées proprement avant de lancer l'app.
    """
    try:
        DevBoardApp().run()
    except KeyboardInterrupt:
        pass  # Ctrl+C propre hors Textual (ex: pendant le démarrage)
    except Exception as exc:
        # Erreur fatale : afficher un message lisible plutôt qu'un traceback brut
        import sys
        print(f"devboard: erreur au démarrage — {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
