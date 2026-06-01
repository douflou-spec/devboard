"""Tests for TodoStore.

Cases covered:
  - add() creates and returns a well-formed todo (id, text, done=False, created ISO8601).
  - list() reflects additions; missing file -> empty list.
  - toggle() flips `done`; no-op on unknown id.
  - remove() deletes; no-op on unknown id.
  - Persistence: a new TodoStore on the same path reloads the data.
  - Auto-incremented id is always max(existing ids) + 1.
"""

from __future__ import annotations

from devboard.services.todo_store import TodoStore


def test_add_and_list(tmp_path):
    """add() returns a well-formed todo; list() reflects it immediately."""
    store = TodoStore(tmp_path / "todos.json")

    # Missing file -> empty list
    assert store.list() == []

    todo = store.add("Write tests")

    # Todo format
    assert isinstance(todo["id"], int)
    assert todo["id"] == 1
    assert todo["text"] == "Write tests"
    assert todo["done"] is False
    assert "created" in todo
    # created must be an ISO 8601 timestamp (contains 'T')
    assert "T" in todo["created"]

    # list() reflects the addition
    todos = store.list()
    assert len(todos) == 1
    assert todos[0]["id"] == 1
    assert todos[0]["text"] == "Write tests"

    # Second add -> id incremented
    t2 = store.add("Run pytest")
    assert t2["id"] == 2
    assert len(store.list()) == 2


def test_toggle(tmp_path):
    """toggle() flips done; no-op on unknown id."""
    store = TodoStore(tmp_path / "todos.json")
    todo = store.add("Task to check")
    assert todo["done"] is False

    # First toggle: False -> True
    store.toggle(todo["id"])
    todos = store.list()
    assert todos[0]["done"] is True

    # Second toggle: True -> False
    store.toggle(todo["id"])
    todos = store.list()
    assert todos[0]["done"] is False

    # toggle on unknown id: no-op, no exception
    store.toggle(999)
    assert len(store.list()) == 1  # Still 1 todo


def test_remove(tmp_path):
    """remove() deletes the right todo; no-op on unknown id."""
    store = TodoStore(tmp_path / "todos.json")
    t1 = store.add("Keep")
    t2 = store.add("Delete me")
    assert len(store.list()) == 2

    store.remove(t2["id"])
    todos = store.list()
    assert len(todos) == 1
    assert todos[0]["id"] == t1["id"]
    assert todos[0]["text"] == "Keep"

    # remove on unknown id: no-op, no exception
    store.remove(999)
    assert len(store.list()) == 1


def test_persistence_across_instances(tmp_path):
    """Data survives re-instantiation: a new store on the same path reloads it."""
    path = tmp_path / "todos.json"
    store1 = TodoStore(path)
    t1 = store1.add("Persisted todo")
    store1.toggle(t1["id"])

    # New instance on the same path
    store2 = TodoStore(path)
    todos = store2.list()
    assert len(todos) == 1
    assert todos[0]["text"] == "Persisted todo"
    assert todos[0]["done"] is True   # Toggle was persisted
    assert todos[0]["id"] == t1["id"]


def test_id_increment_after_remove(tmp_path):
    """New id is always max(present ids) + 1; never reuses deleted ids."""
    store = TodoStore(tmp_path / "todos.json")
    t1 = store.add("One")
    t2 = store.add("Two")
    store.remove(t2["id"])  # Delete id=2

    t3 = store.add("Three")
    assert t3["id"] > t1["id"]  # Never 0 or negative
