"""Calendar widget.

PHASE 4/5. MVP: today's date, ISO week number, current-month mini-calendar
with today highlighted. No ICS (future roadmap item).
Hourly refresh to handle midnight transitions.
"""

from __future__ import annotations

import calendar
import datetime

from textual.widgets import Static


class CalendarWidget(Static):
    """Today's date + monthly mini-calendar panel."""

    def on_mount(self) -> None:
        self.border_title = "📅  Calendar"
        self.refresh_data()
        self.set_interval(3600, self.refresh_data)

    def refresh_data(self) -> None:
        try:
            self._render_calendar()
        except Exception as exc:
            self.update(f"[red]Calendar error[/red]\n[dim]{exc}[/dim]")

    def _render_calendar(self) -> None:
        today = datetime.date.today()
        week_num = today.isocalendar()[1]
        day_label = today.strftime("%A %d %B %Y")
        month_name = today.strftime("%B %Y")

        # ISO week starts Monday (firstweekday=0)
        cal = calendar.Calendar(firstweekday=0)
        weeks = cal.monthdayscalendar(today.year, today.month)

        lines: list[str] = [
            f"[bold]{day_label}[/bold]",
            f"[dim]Week {week_num}[/dim]",
            "",
            f"[bold]{month_name:^20}[/bold]",
            "[dim]Mo  Tu  We  Th  Fr [/dim][yellow]Sa  Su[/yellow]",
        ]

        for week in weeks:
            row: list[str] = []
            for i, day in enumerate(week):
                if day == 0:
                    row.append("    ")
                elif day == today.day:
                    row.append(f"[bold green reverse]{day:2d}[/bold green reverse]  ")
                elif i >= 5:  # Saturday (5) / Sunday (6)
                    row.append(f"[dim yellow]{day:2d}[/dim yellow]  ")
                else:
                    row.append(f"{day:2d}  ")
            lines.append("".join(row).rstrip())

        self.update("\n".join(lines))
