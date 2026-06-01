"""Git activity widget.

PHASE 4/5. Source: services/git_service (subprocess, sync).
Shows current branch, working-tree status and last 5 commits.
Auto-refresh every 30 s. If not a repo → graceful degraded state.
"""

from __future__ import annotations

from textual.widgets import Static

from devboard.services.git_service import (
    current_branch,
    is_git_repo,
    recent_commits,
    status_summary,
)

_SUBJECT_MAX = 28


class GitActivityWidget(Static):
    """Git activity panel for the current working directory."""

    REFRESH_INTERVAL = 30  # seconds

    def on_mount(self) -> None:
        self.border_title = "🌿  Git"
        self.set_interval(self.REFRESH_INTERVAL, self.refresh_data)
        self.refresh_data()

    def refresh_data(self) -> None:
        try:
            self._render_git()
        except Exception as exc:
            self.update(f"[red]Git error[/red]\n[dim]{exc}[/dim]")

    def _render_git(self) -> None:
        if not is_git_repo():
            self.update(
                "[dim]No git repository detected.\n\n"
                "Launch [bold]devboard[/bold] from inside\n"
                "a git repo to see activity here.[/dim]"
            )
            return

        branch = current_branch() or "detached HEAD"
        status = status_summary()
        commits = recent_commits(5)

        parts: list[str] = []
        if status["modified"]:
            parts.append(f"[yellow]~{status['modified']}[/yellow]")
        if status["added"]:
            parts.append(f"[green]+{status['added']}[/green]")
        if status["untracked"]:
            parts.append(f"[dim]?{status['untracked']}[/dim]")
        status_str = " ".join(parts) if parts else "[green]✓ clean[/green]"

        lines: list[str] = [
            f"[bold]Branch :[/bold] [cyan]{branch}[/cyan]",
            f"[bold]Status :[/bold] {status_str}",
            "",
            "[dim]── Recent commits ─────────────────[/dim]",
        ]

        if commits:
            for c in commits:
                subj = c["subject"]
                if len(subj) > _SUBJECT_MAX:
                    subj = subj[:_SUBJECT_MAX - 1] + "…"
                lines.append(
                    f"  [dim cyan]{c['hash']}[/dim cyan]"
                    f"  {subj}"
                    f"  [dim]{c['rel_date']}[/dim]"
                )
        else:
            lines.append("  [dim]No commits yet.[/dim]")

        self.update("\n".join(lines))
