"""Widget activité git.

PHASE 4/5 du PLAN.md. Source : services/git_service (subprocess, sync).
Affiche branche courante + résumé statut + table des 5 derniers commits.
Auto-refresh toutes les 30 s. Si pas un repo -> message dégradé, pas de crash.

Phase 5 : outer try/except → crash impossible même si git produit un résultat
inattendu. Commits tronqués à 28 chars pour terminal étroit.
"""

from __future__ import annotations

from textual.widgets import Static

from devboard.services.git_service import (
    current_branch,
    is_git_repo,
    recent_commits,
    status_summary,
)

# Longueur max du sujet de commit (compatible terminal ~80 cols)
_SUBJECT_MAX = 28


class GitActivityWidget(Static):
    """Panneau activité git du repo courant."""

    REFRESH_INTERVAL = 30  # secondes

    def on_mount(self) -> None:
        """Premier refresh + auto-refresh via set_interval."""
        self.border_title = "🌿  Git"
        self.set_interval(self.REFRESH_INTERVAL, self.refresh_data)
        self.refresh_data()

    def refresh_data(self) -> None:
        """Recharge branche/statut/commits et réaffiche (gère non-repo et erreurs)."""
        try:
            self._render_git()
        except Exception as exc:
            # Guard ultime : git_service est déjà robuste, mais sécurité absolue
            self.update(
                "[red]Erreur lecture git[/red]\n"
                f"[dim]{exc}[/dim]"
            )

    def _render_git(self) -> None:
        if not is_git_repo():
            self.update(
                "[dim]Pas de dépôt git détecté.\n\n"
                "Lance [bold]devboard[/bold] depuis\n"
                "un dépôt git pour voir\n"
                "l'activité ici.[/dim]"
            )
            return

        branch = current_branch() or "HEAD détachée"
        status = status_summary()
        commits = recent_commits(5)

        # Résumé statut coloré
        parts: list[str] = []
        if status["modified"]:
            parts.append(f"[yellow]~{status['modified']}[/yellow]")
        if status["added"]:
            parts.append(f"[green]+{status['added']}[/green]")
        if status["untracked"]:
            parts.append(f"[dim]?{status['untracked']}[/dim]")
        status_str = " ".join(parts) if parts else "[green]✓ propre[/green]"

        lines: list[str] = [
            f"[bold]Branche :[/bold] [cyan]{branch}[/cyan]",
            f"[bold]Statut  :[/bold] {status_str}",
            "",
            "[dim]── Commits ────────────────────[/dim]",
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
            lines.append("  [dim]Aucun commit.[/dim]")

        self.update("\n".join(lines))
