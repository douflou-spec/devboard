"""Tests git_service — PHASE 6 du PLAN.md.

Stratégie : créer un repo git temporaire (subprocess git init + commit) dans tmp_path.
Skip propre si git n'est pas installé.

Cas couverts :
  - Hors repo : toutes les fonctions retournent valeurs vides/None, pas d'exception.
  - is_git_repo() : True dans un repo, False hors repo.
  - current_branch() : nom de la branche après init+commit.
  - recent_commits() : structure dict correcte, ordre anti-chronologique.
  - status_summary() : détecte modified / added / untracked.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from devboard.services import git_service

# Skip tout le module si git absent
pytestmark = pytest.mark.skipif(
    shutil.which("git") is None,
    reason="git non installé",
)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _git(path: Path, *args: str) -> None:
    """Lance une commande git dans path. Lève CalledProcessError en cas d'échec."""
    subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
    )


def _make_repo(path: Path) -> str:
    """Initialise un repo git avec un commit initial. Retourne le nom de branche."""
    _git(path, "init")
    # Identité locale (nécessaire pour committer, même en CI)
    _git(path, "config", "user.email", "test@devboard.test")
    _git(path, "config", "user.name", "devboard-test")
    # Désactiver autocrlf pour éviter les surprises Windows
    _git(path, "config", "core.autocrlf", "false")
    (path / "README.md").write_text("# devboard test\n", encoding="utf-8")
    _git(path, "add", "README.md")
    _git(path, "commit", "-m", "Initial commit")
    # Récupérer le vrai nom de branche (main ou master selon la config git globale)
    branch = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return branch


# ── Tests ─────────────────────────────────────────────────────────────────────


def test_not_a_repo(tmp_path):
    """Hors d'un repo git : toutes les fonctions retournent des valeurs vides/None."""
    assert git_service.is_git_repo(tmp_path) is False
    assert git_service.current_branch(tmp_path) is None
    assert git_service.status_summary(tmp_path) == {
        "modified": 0, "added": 0, "untracked": 0
    }
    assert git_service.recent_commits(5, tmp_path) == []


def test_branch_and_commits(tmp_path):
    """Dans un repo avec commits : branch et commits sont corrects."""
    branch = _make_repo(tmp_path)

    assert git_service.is_git_repo(tmp_path) is True
    assert git_service.current_branch(tmp_path) == branch

    # Un seul commit pour l'instant
    commits = git_service.recent_commits(5, tmp_path)
    assert len(commits) == 1
    c = commits[0]
    assert c["subject"] == "Initial commit"
    assert len(c["hash"]) >= 6          # Hash court non vide
    # L'auteur exact dépend de l'environnement (GIT_AUTHOR_NAME peut surcharger
    # le user.name local, ex. sur un runner CI). On vérifie seulement que le
    # champ est parsé et non vide — c'est le rôle de recent_commits.
    assert isinstance(c["author"], str) and c["author"]
    assert c["rel_date"]                # Non vide (ex. "seconds ago")

    # Deuxième commit → apparaît en tête de liste
    (tmp_path / "app.py").write_text("# app\n", encoding="utf-8")
    _git(tmp_path, "add", "app.py")
    _git(tmp_path, "commit", "-m", "Add app.py")

    commits2 = git_service.recent_commits(5, tmp_path)
    assert len(commits2) == 2
    assert commits2[0]["subject"] == "Add app.py"   # Plus récent en premier
    assert commits2[1]["subject"] == "Initial commit"

    # Limite n respectée
    commits_limited = git_service.recent_commits(1, tmp_path)
    assert len(commits_limited) == 1
    assert commits_limited[0]["subject"] == "Add app.py"


def test_status_summary(tmp_path):
    """status_summary détecte correctement les 3 catégories."""
    _make_repo(tmp_path)

    # Repo propre après commit
    status = git_service.status_summary(tmp_path)
    assert status == {"modified": 0, "added": 0, "untracked": 0}

    # Fichier non suivi
    (tmp_path / "untracked.txt").write_text("new", encoding="utf-8")
    status = git_service.status_summary(tmp_path)
    assert status["untracked"] >= 1
    assert status["modified"] == 0
    assert status["added"] == 0

    # Nouveau fichier stagé
    (tmp_path / "staged.txt").write_text("staged", encoding="utf-8")
    _git(tmp_path, "add", "staged.txt")
    status = git_service.status_summary(tmp_path)
    assert status["added"] >= 1

    # Fichier suivi modifié (non stagé)
    (tmp_path / "README.md").write_text("# modified\n", encoding="utf-8")
    status = git_service.status_summary(tmp_path)
    assert status["modified"] >= 1
