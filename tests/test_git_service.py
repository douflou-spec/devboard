"""Tests for git_service.

Strategy: create a temporary git repo (subprocess git init + commit) in tmp_path,
then verify each function. Skip the whole module if git is not installed.

Cases covered:
  - Outside a repo: all functions return empty/None, no exception.
  - is_git_repo(): True in a repo, False outside.
  - current_branch(): branch name after init + commit.
  - recent_commits(): correct dict structure, reverse-chronological order.
  - status_summary(): detects modified / added / untracked.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from devboard.services import git_service

# Skip the whole module if git is not installed
pytestmark = pytest.mark.skipif(
    shutil.which("git") is None,
    reason="git not installed",
)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _git(path: Path, *args: str) -> None:
    """Run a git command in path. Raises CalledProcessError on failure."""
    subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
    )


def _make_repo(path: Path) -> str:
    """Initialise a git repo with one commit. Returns the branch name."""
    _git(path, "init")
    # Local identity (required to commit, even on CI runners)
    _git(path, "config", "user.email", "test@devboard.test")
    _git(path, "config", "user.name", "devboard-test")
    # Disable autocrlf to avoid Windows line-ending surprises
    _git(path, "config", "core.autocrlf", "false")
    (path / "README.md").write_text("# devboard test\n", encoding="utf-8")
    _git(path, "add", "README.md")
    _git(path, "commit", "-m", "Initial commit")
    # Read the actual branch name (may be main or master depending on git config)
    branch = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return branch


# ── Tests ─────────────────────────────────────────────────────────────────────


def test_not_a_repo(tmp_path):
    """Outside a git repo: all functions return empty/None without exception."""
    assert git_service.is_git_repo(tmp_path) is False
    assert git_service.current_branch(tmp_path) is None
    assert git_service.status_summary(tmp_path) == {
        "modified": 0, "added": 0, "untracked": 0
    }
    assert git_service.recent_commits(5, tmp_path) == []


def test_branch_and_commits(tmp_path):
    """Inside a repo with commits: branch and commit data are correct."""
    branch = _make_repo(tmp_path)

    assert git_service.is_git_repo(tmp_path) is True
    assert git_service.current_branch(tmp_path) == branch

    # One commit so far
    commits = git_service.recent_commits(5, tmp_path)
    assert len(commits) == 1
    c = commits[0]
    assert c["subject"] == "Initial commit"
    assert len(c["hash"]) >= 6          # Short hash is non-empty
    # The exact author depends on the environment (GIT_AUTHOR_NAME may override
    # the local user.name, e.g. on a CI runner). We only check it is parsed
    # and non-empty — that is the responsibility of recent_commits.
    assert isinstance(c["author"], str) and c["author"]
    assert c["rel_date"]                # Non-empty (e.g. "seconds ago")

    # Second commit -> appears at the top of the list
    (tmp_path / "app.py").write_text("# app\n", encoding="utf-8")
    _git(tmp_path, "add", "app.py")
    _git(tmp_path, "commit", "-m", "Add app.py")

    commits2 = git_service.recent_commits(5, tmp_path)
    assert len(commits2) == 2
    assert commits2[0]["subject"] == "Add app.py"    # Most recent first
    assert commits2[1]["subject"] == "Initial commit"

    # n parameter is respected
    commits_limited = git_service.recent_commits(1, tmp_path)
    assert len(commits_limited) == 1
    assert commits_limited[0]["subject"] == "Add app.py"


def test_status_summary(tmp_path):
    """status_summary correctly detects all three categories."""
    _make_repo(tmp_path)

    # Clean repo after commit
    status = git_service.status_summary(tmp_path)
    assert status == {"modified": 0, "added": 0, "untracked": 0}

    # Untracked file
    (tmp_path / "untracked.txt").write_text("new", encoding="utf-8")
    status = git_service.status_summary(tmp_path)
    assert status["untracked"] >= 1
    assert status["modified"] == 0
    assert status["added"] == 0

    # Staged new file
    (tmp_path / "staged.txt").write_text("staged", encoding="utf-8")
    _git(tmp_path, "add", "staged.txt")
    status = git_service.status_summary(tmp_path)
    assert status["added"] >= 1

    # Tracked file modified (unstaged)
    (tmp_path / "README.md").write_text("# modified\n", encoding="utf-8")
    status = git_service.status_summary(tmp_path)
    assert status["modified"] >= 1
