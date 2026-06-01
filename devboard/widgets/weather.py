"""Widget météo.

PHASE 4/5 du PLAN.md. Source de données : services/weather_api.get_weather().
Auto-refresh toutes les 15 min via set_interval.
L'appel réseau est dans un worker async (run_worker) → jamais bloquant.

Phase 5 :
- border_subtitle indique "⟳ actualisation…" pendant le fetch, puis l'heure.
- Outer try/except dans refresh_data → crash impossible même sur erreur inattendue.
"""

from __future__ import annotations

import datetime

from textual.widgets import Static

from devboard.services.weather_api import get_weather


class WeatherWidget(Static):
    """Panneau météo avec auto-refresh asynchrone et indicateur de chargement."""

    REFRESH_INTERVAL = 15 * 60  # secondes

    def __init__(self, city: str, **kwargs) -> None:
        """city : ville à afficher (issue de la config)."""
        super().__init__(**kwargs)
        self._city = city

    def on_mount(self) -> None:
        """Lance le premier refresh et programme l'auto-refresh."""
        self.border_title = "🌤️  Météo"
        self.border_subtitle = "⟳ chargement…"
        self.update("[dim]Récupération des données météo…[/dim]")
        self.set_interval(self.REFRESH_INTERVAL, self._trigger_refresh)
        self._trigger_refresh()

    def _trigger_refresh(self) -> None:
        """Lance refresh_data() dans un worker async (non-bloquant).

        Met à jour le border_subtitle pour indiquer l'état de chargement.
        """
        self.border_subtitle = "⟳ actualisation…"
        self.run_worker(
            self.refresh_data(),
            exclusive=True,
            group="weather-refresh",
            exit_on_error=False,
        )

    async def refresh_data(self) -> None:
        """Appelle get_weather() et met à jour l'affichage.

        Gère None (offline), erreurs inattendues, et met à jour le subtitle.
        """
        try:
            data = await get_weather(self._city)
        except Exception:
            # get_weather() absorbe déjà les erreurs, mais guard ultime
            data = None

        now = datetime.datetime.now().strftime("%H:%M")

        if data is None:
            self.border_subtitle = f"[!] indisponible · {now}"
            self.update(
                "[bold red]Météo indisponible[/bold red]\n\n"
                "[dim]Réseau absent ou ville introuvable.\n"
                "Le dashboard reste fonctionnel.[/dim]"
            )
            return

        self.border_subtitle = f"màj {now}"
        self.update(
            f"[bold cyan]{data['city']}[/bold cyan]\n\n"
            f"  {data['emoji']}  [bold]{data['condition']}[/bold]\n\n"
            f"  [bold white]{data['temp']:.1f}°C[/bold white]   "
            f"[dim]↓ {data['temp_min']:.0f}°  ↑ {data['temp_max']:.0f}°[/dim]\n"
            f"  [dim]Vent {data['wind']:.0f} km/h[/dim]"
        )
