"""Activité git du répertoire courant via subprocess.

PHASE 2 du PLAN.md. Testé par tests/test_git_service.py (Phase 6).

ROBUSTESSE : si git est absent ou si le cwd n'est pas un repo, retourner des
valeurs vides/None — ne JAMAIS lever d'exception vers l'appelant.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def _run(args: list[str], cwd: str | Path | None = None) -> str | None:
    """Lance une commande git et retourne stdout stripped, ou None en cas d'erreur.

    Capture stderr pour éviter les messages parasites dans le terminal.
    Retourne None si git est absent, si le cwd n'est pas un repo, ou si
    la commande échoue pour toute autre raison.
    """
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return None


def is_git_repo(cwd: str | Path | None = None) -> bool:
    """True si cwd (ou le cwd courant) est dans un dépôt git."""
    return _run(["rev-parse", "--git-dir"], cwd=cwd) is not None


def current_branch(cwd: str | Path | None = None) -> str | None:
    """Nom de la branche courante, ou None si indisponible."""
    return _run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd)


def status_summary(cwd: str | Path | None = None) -> dict:
    """Résumé du `git status`.

    Retourne {"modified": int, "added": int, "untracked": int}.
    Tous à 0 si pas un repo.
    """
    empty = {"modified": 0, "added": 0, "untracked": 0}
    output = _run(["status", "--porcelain"], cwd=cwd)
    if output is None:
        return empty

    modified = added = untracked = 0
    for line in output.splitlines():
        if len(line) < 2:
            continue
        xy = line[:2]
        if "?" in xy:
            untracked += 1
        elif xy[0] in ("A", "C", "R") or xy[1] in ("A",):
            added += 1
        elif "M" in xy or "D" in xy:
            modified += 1

    return {"modified": modified, "added": added, "untracked": untracked}


def recent_commits(n: int = 5, cwd: str | Path | None = None) -> list[dict]:
    """Les n derniers commits.

    Utilise: git log -n N --pretty=format:%h|%s|%an|%ar
    Retourne une liste de {"hash": str, "subject": str, "author": str, "rel_date": str}.
    Liste vide si pas un repo ou aucun commit.
    """
    output = _run(
        ["log", f"-n{n}", "--pretty=format:%h|%s|%an|%ar"],
        cwd=cwd,
    )
    if not output:
        return []

    commits = []
    for line in output.splitlines():
        parts = line.split("|", 3)
        if len(parts) == 4:
            commits.append(
                {
                    "hash": parts[0],
                    "subject": parts[1],
                    "author": parts[2],
                    "rel_date": parts[3],
                }
            )
    return commits
