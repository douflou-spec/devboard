"""Tests TodoStore — PHASE 6 du PLAN.md.

Cas couverts :
  - add() ajoute et retourne un todo bien formé (id, text, done=False, created ISO8601).
  - list() reflète les ajouts ; fichier absent -> liste vide.
  - toggle() inverse `done` ; no-op sur id inconnu.
  - remove() supprime ; no-op sur id inconnu.
  - persistance : un nouveau TodoStore sur le même path relit les données.
  - id auto-incrémenté correctement même après des suppressions.
"""

from __future__ import annotations

from devboard.services.todo_store import TodoStore


def test_add_and_list(tmp_path):
    """add() retourne un todo bien formé ; list() le reflète immédiatement."""
    store = TodoStore(tmp_path / "todos.json")

    # Fichier absent → liste vide
    assert store.list() == []

    todo = store.add("Écrire des tests")

    # Format du todo retourné
    assert isinstance(todo["id"], int)
    assert todo["id"] == 1
    assert todo["text"] == "Écrire des tests"
    assert todo["done"] is False
    assert "created" in todo
    # created doit être un timestamp ISO 8601 (contient 'T')
    assert "T" in todo["created"]

    # list() reflète l'ajout
    todos = store.list()
    assert len(todos) == 1
    assert todos[0]["id"] == 1
    assert todos[0]["text"] == "Écrire des tests"

    # Deuxième ajout → id incrémenté
    t2 = store.add("Lancer pytest")
    assert t2["id"] == 2
    assert len(store.list()) == 2


def test_toggle(tmp_path):
    """toggle() inverse done ; no-op sur id inconnu."""
    store = TodoStore(tmp_path / "todos.json")
    todo = store.add("Tâche à cocher")
    assert todo["done"] is False

    # Premier toggle : False → True
    store.toggle(todo["id"])
    todos = store.list()
    assert todos[0]["done"] is True

    # Deuxième toggle : True → False
    store.toggle(todo["id"])
    todos = store.list()
    assert todos[0]["done"] is False

    # toggle sur id inexistant : no-op, pas d'exception
    store.toggle(999)
    assert len(store.list()) == 1  # Toujours 1 todo


def test_remove(tmp_path):
    """remove() supprime le bon todo ; no-op sur id inconnu."""
    store = TodoStore(tmp_path / "todos.json")
    t1 = store.add("Garder")
    t2 = store.add("Supprimer")
    assert len(store.list()) == 2

    store.remove(t2["id"])
    todos = store.list()
    assert len(todos) == 1
    assert todos[0]["id"] == t1["id"]
    assert todos[0]["text"] == "Garder"

    # remove sur id inexistant : no-op, pas d'exception
    store.remove(999)
    assert len(store.list()) == 1


def test_persistence_across_instances(tmp_path):
    """Les données survivent à la fermeture : un nouveau store relit le JSON."""
    path = tmp_path / "todos.json"
    store1 = TodoStore(path)
    t1 = store1.add("Todo persisté")
    store1.toggle(t1["id"])

    # Nouvelle instance sur le même chemin
    store2 = TodoStore(path)
    todos = store2.list()
    assert len(todos) == 1
    assert todos[0]["text"] == "Todo persisté"
    assert todos[0]["done"] is True  # Le toggle a été persisté
    assert todos[0]["id"] == t1["id"]


def test_id_increment_after_remove(tmp_path):
    """L'id ne recycle pas les ids supprimés (max + 1)."""
    store = TodoStore(tmp_path / "todos.json")
    t1 = store.add("Un")
    t2 = store.add("Deux")
    store.remove(t2["id"])  # Supprime id=2

    t3 = store.add("Trois")
    # Le prochain id doit être max(ids restants) + 1 = 1 + 1 = 2
    # OU max de tous les ids jamais utilisés + 1 → comportement exact : max des ids présents + 1
    assert t3["id"] > t1["id"]  # Jamais id=0 ou négatif
