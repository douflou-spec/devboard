"""Widget agenda / calendrier du jour.

PHASE 4/5 du PLAN.md.

MVP : date du jour, numéro de semaine, mini-calendrier du mois,
jour courant surligné en vert, weekends en dim yellow.
Refresh horaire pour passer minuit proprement.
PAS d'ICS (amélioration future — PLAN §7).

Phase 5 : outer try/except → crash impossible.
"""

from __future__ import annotations

import calendar
import datetime

from textual.widgets import Static


class CalendarWidget(Static):
    """Panneau agenda du jour + mini-calendrier mensuel."""

    def on_mount(self) -> None:
        """Affiche le calendrier du mois courant, refresh toutes les heures."""
        self.border_title = "📅  Agenda"
        self.refresh_data()
        self.set_interval(3600, self.refresh_data)

    def refresh_data(self) -> None:
        """Recalcule et réaffiche le calendrier du mois courant, jour surligné."""
        try:
            self._render_calendar()
        except Exception as exc:
            # Ne devrait jamais arriver (stdlib pure), mais garde ultime
            self.update(f"[red]Erreur calendrier[/red]\n[dim]{exc}[/dim]")

    def _render_calendar(self) -> None:
        today = datetime.date.today()
        week_num = today.isocalendar()[1]
        day_label = today.strftime("%A %d %B %Y")
        month_name = today.strftime("%B %Y")

        # Semaine ISO commence le lundi (firstweekday=0)
        cal = calendar.Calendar(firstweekday=0)
        weeks = cal.monthdayscalendar(today.year, today.month)

        lines: list[str] = [
            f"[bold]{day_label}[/bold]",
            f"[dim]Semaine {week_num}[/dim]",
            "",
            f"[bold]{month_name:^20}[/bold]",
            "[dim]Lu  Ma  Me  Je  Ve [/dim][yellow]Sa  Di[/yellow]",
        ]

        for week in weeks:
            row: list[str] = []
            for i, day in enumerate(week):
                if day == 0:
                    row.append("    ")
                elif day == today.day:
                    row.append(f"[bold green reverse]{day:2d}[/bold green reverse]  ")
                elif i >= 5:  # Samedi (5) / Dimanche (6)
                    row.append(f"[dim yellow]{day:2d}[/dim yellow]  ")
                else:
                    row.append(f"{day:2d}  ")
            lines.append("".join(row).rstrip())

        self.update("\n".join(lines))
