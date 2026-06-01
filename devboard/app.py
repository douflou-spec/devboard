"""Main Textual application + 2x2 layout.

Bindings: q=quit, r=refresh all, a=add a todo.
Console entry point for `devboard` -> main().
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


# ── Add-todo modal ────────────────────────────────────────────────────────────


class AddTodoModal(ModalScreen):
    """Modal screen for entering a new todo."""

    BINDINGS = [("escape", "cancel", "Cancel")]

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
            yield Label("✅  New todo:", id="modal-label")
            yield Input(placeholder="Describe your task…", id="todo-input")

    def on_mount(self) -> None:
        self.query_one("#todo-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Confirm the input (Enter)."""
        value = event.value.strip()
        self.dismiss(value if value else None)

    def action_cancel(self) -> None:
        """Cancel and close the modal (Escape)."""
        self.dismiss(None)


# ── Main application ───────────────────────────────────────────────────────────


class DevBoardApp(App):
    """Dashboard TUI: weather, calendar, todos, git activity."""

    CSS_PATH = "styles/app.tcss"
    TITLE = "devboard"
    SUB_TITLE = "Developer Dashboard"

    BINDINGS = [
        ("q", "quit",        "Quit"),
        ("r", "refresh_all", "Refresh"),
        ("a", "add_todo",    "Add todo"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._config = load_config()

    def compose(self) -> ComposeResult:
        """Header + 2×2 Grid (4 widgets) + Footer."""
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
        """Refresh all 4 panels. Robust: a missing widget never crashes the app."""
        try:
            self.query_one(WeatherWidget)._trigger_refresh()
        except Exception:
            pass
        for widget_type in (CalendarWidget, TodosWidget, GitActivityWidget):
            try:
                self.query_one(widget_type).refresh_data()  # type: ignore[union-attr]
            except Exception:
                pass
        self.notify("Refreshing…", title="devboard")

    def action_add_todo(self) -> None:
        """Open the input modal and add the todo if confirmed."""

        def _on_result(text: str | None) -> None:
            if text:
                self.query_one(TodosWidget).add_todo(text)
                self.notify(f'Todo added: "{text}"', title="devboard")

        self.push_screen(AddTodoModal(), _on_result)


# ── Entry point ────────────────────────────────────────────────────────────────


def main() -> None:
    """Console entry point (`devboard`).

    Config errors are caught cleanly before launching the app.
    """
    try:
        DevBoardApp().run()
    except KeyboardInterrupt:
        pass  # Clean Ctrl+C outside Textual (e.g. during startup)
    except Exception as exc:
        # Fatal error: print a readable message instead of a raw traceback
        import sys
        print(f"devboard: startup error — {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
