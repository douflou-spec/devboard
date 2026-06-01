"""Git activity for the current working directory via subprocess.

ROBUSTNESS: if git is missing or the cwd is not a repo, return empty/None
values — NEVER raise an exception to the caller.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def _run(args: list[str], cwd: str | Path | None = None) -> str | None:
    """Run a git command and return stripped stdout, or None on any error.

    Captures stderr to avoid noise in the terminal.
    Returns None if git is absent, cwd is not a repo, or the command fails.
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
    """Return True if cwd (or the process cwd) is inside a git repository."""
    return _run(["rev-parse", "--git-dir"], cwd=cwd) is not None


def current_branch(cwd: str | Path | None = None) -> str | None:
    """Return the current branch name, or None if unavailable."""
    return _run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd)


def status_summary(cwd: str | Path | None = None) -> dict:
    """Return a summary of `git status`.

    Returns {"modified": int, "added": int, "untracked": int}.
    All zeros if not a repo.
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
    """Return the n most recent commits.

    Uses: git log -n N --pretty=format:%h|%s|%an|%ar
    Returns a list of {"hash": str, "subject": str, "author": str, "rel_date": str}.
    Empty list if not a repo or no commits yet.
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
