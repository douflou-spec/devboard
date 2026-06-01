"""Weather widget.

PHASE 4/5. Source: services/weather_api.get_weather().
Auto-refresh every 15 min via set_interval.
Network call runs in an async worker (run_worker) — never blocks the UI.
border_subtitle shows loading state and last-updated time.
"""

from __future__ import annotations

import datetime

from textual.widgets import Static

from devboard.services.weather_api import get_weather


class WeatherWidget(Static):
    """Weather panel with async auto-refresh."""

    REFRESH_INTERVAL = 15 * 60  # seconds

    def __init__(self, city: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self._city = city

    def on_mount(self) -> None:
        self.border_title = "🌤️  Weather"
        self.border_subtitle = "⟳ loading…"
        self.update("[dim]Fetching weather data…[/dim]")
        self.set_interval(self.REFRESH_INTERVAL, self._trigger_refresh)
        self._trigger_refresh()

    def _trigger_refresh(self) -> None:
        """Schedule an async refresh worker (non-blocking)."""
        self.border_subtitle = "⟳ refreshing…"
        self.run_worker(
            self.refresh_data(),
            exclusive=True,
            group="weather-refresh",
            exit_on_error=False,
        )

    async def refresh_data(self) -> None:
        """Fetch weather and update display. Handles None and unexpected errors."""
        try:
            data = await get_weather(self._city)
        except Exception:
            data = None

        now = datetime.datetime.now().strftime("%H:%M")

        if data is None:
            self.border_subtitle = f"[!] unavailable · {now}"
            self.update(
                "[bold red]Weather unavailable[/bold red]\n\n"
                "[dim]No network or city not found.\n"
                "The dashboard keeps working.[/dim]"
            )
            return

        self.border_subtitle = f"updated {now}"
        self.update(
            f"[bold cyan]{data['city']}[/bold cyan]\n\n"
            f"  {data['emoji']}  [bold]{data['condition']}[/bold]\n\n"
            f"  [bold white]{data['temp']:.1f}°C[/bold white]   "
            f"[dim]↓ {data['temp_min']:.0f}°  ↑ {data['temp_max']:.0f}°[/dim]\n"
            f"  [dim]Wind {data['wind']:.0f} km/h[/dim]"
        )
