# PROMPTS de lancement — `devboard`

Prompts prêts à copier-coller pour piloter un agent **Sonnet** phase par phase.
Lance-les **dans l'ordre**, un à la fois, en validant le critère d'acceptation avant de passer au suivant.

**Prérequis (à faire une fois, manuellement) :**
- Place `PLAN.md` à la racine du projet `devboard/` (à côté de `pyproject.toml`).
- Crée et active un venv, puis : `pip install -e ".[dev]"`
- Règle le modèle sur `claude-sonnet-4-6` et l'effort indiqué pour chaque phase.

> 💡 Les stubs existent déjà (signatures + docstrings + `# TODO Phase N`). L'agent doit
> **remplacer les `raise NotImplementedError` / `...`** par l'implémentation, sans changer
> les signatures publiques ni l'architecture décrite dans `PLAN.md`.

---

## Phase 1 — Scaffolding & config · effort: **medium**

```
Lis PLAN.md (§3 Phase 1) et config.py. Implémente la Phase 1 uniquement.
Complète ensure_default_config() et load_config() dans devboard/config.py.
Ne touche à aucun autre fichier. Respecte les signatures existantes.
Critère d'acceptation : `python -c "import devboard.config; devboard.config.load_config()"`
crée ~/.config/devboard/config.toml s'il n'existe pas et renvoie un objet Config valide.
Lance cette commande pour vérifier, puis arrête-toi et résume ce que tu as fait.
```

## Phase 2 — Services · effort: **high**

```
Lis PLAN.md (§3 Phase 2). Implémente les 3 services, sans toucher à l'UI :
- devboard/services/todo_store.py (CRUD + persistance atomique via os.replace)
- devboard/services/git_service.py (subprocess git ; robustesse hors-repo, jamais d'exception)
- devboard/services/weather_api.py (Open-Meteo, httpx async, describe_code + get_weather ; None sur erreur)
Respecte strictement les signatures et formats de données des docstrings.
Critère d'acceptation : les 3 modules s'importent sans erreur et la logique est cohérente
avec les tests décrits en Phase 6 (mais n'écris pas encore les tests ici).
Arrête-toi et résume.
```

## Phase 3 — App Textual & layout · effort: **high**

```
Lis PLAN.md (§3 Phase 3) et devboard/app.py + devboard/styles/app.tcss.
Implémente l'app Textual : compose() avec Header + Grid 2x2 (4 placeholders Static pour l'instant)
+ Footer ; bindings q/r/a ; main() charge la config et lance l'app.
Soigne app.tcss (grille 2x2, bordures arrondies, thème sombre, titres de panneaux) — c'est le hook visuel.
Utilise la doc Textual ; n'invente pas d'API. Vérifie la version installée si besoin.
Critère d'acceptation : `devboard` affiche 4 panneaux bordés + footer des raccourcis, `q` quitte proprement.
Teste le lancement (tu peux utiliser `textual run --dev` ou un court timeout), puis arrête-toi et résume.
```

## Phase 4 — Widgets · effort: **medium**

```
Lis PLAN.md (§3 Phase 4) et les 4 fichiers de devboard/widgets/.
Implémente les 4 widgets et branche-les sur les services :
- WeatherWidget (async, auto-refresh 15min, gère None)
- CalendarWidget (mini-calendrier du mois, jour surligné ; PAS d'ICS)
- TodosWidget (ListView/DataTable ; toggle/delete ; persistance via TodoStore)
- GitActivityWidget (branche+statut+5 commits ; auto-refresh 30s ; gère non-repo)
Puis remplace les placeholders du Grid dans app.py par ces widgets et implémente
action_refresh_all() et action_add_todo().
Critère d'acceptation : les 4 panneaux affichent des données réelles ; ajouter/cocher un todo
persiste après redémarrage ; le panneau git reflète le repo courant. Arrête-toi et résume.
```

## Phase 5 — Polish & robustesse · effort: **medium**

```
Lis PLAN.md (§3 Phase 5). Ajoute : indicateur "chargement…" météo (sans bloquer l'UI),
gestion d'erreurs partout (aucun service KO ne doit crasher l'app), notifications self.notify()
sur ajout de todo / refresh, et vérifie le rendu sur terminal étroit.
Teste manuellement : (1) réseau coupé, (2) lancement hors d'un repo git — aucune des deux ne doit crasher.
Arrête-toi et résume.
```

## Phase 6 — Tests · effort: **high**

```
Lis PLAN.md (§3 Phase 6) et les 3 fichiers de tests/ (les cas à couvrir sont en docstring).
Implémente tous les tests : test_todo_store.py, test_git_service.py (repo git temporaire,
skip si git absent), test_weather_api.py (mock HTTP avec respx, tests async).
Critère d'acceptation : `pytest -q` est entièrement vert. Lance-le, corrige les éventuels
bugs révélés dans le code source (pas seulement les tests), puis arrête-toi et résume.
```

## Phase 7 — README & assets · effort: **medium**

```
Lis PLAN.md (§3 Phase 7). Réécris README.md complet dans l'ordre imposé : titre+tagline+badges,
emplacement du GIF (placeholder assets/demo.gif), features, install une commande, usage + tableau
des raccourcis, configuration, motivation, roadmap (cases à cocher), contribution, licence.
Crée aussi un fichier demo.tape exemple pour vhs à la racine.
NE génère PAS le GIF toi-même : laisse le placeholder et documente comment le produire avec vhs.
Arrête-toi et résume ce qui reste à faire manuellement (le GIF).
```

## Phase 8 — Publication GitHub · effort: **medium**

```
Lis PLAN.md (§3 Phase 8). Crée .github/workflows/ci.yml (install + pytest sur Python 3.10/3.11/3.12).
N'exécute aucune commande git push ni gh sans mon accord explicite : prépare seulement les fichiers
et liste-moi les commandes exactes à lancer pour publier (git init/commit, création du repo, push).
Arrête-toi et résume.
```

---

### Rappel stratégie (voir conversation)

- **Modèle :** Sonnet partout (Haiku galère sur Textual/async/mocking).
- **Effort high** sur les phases 2, 3, 6 (logique métier, Textual, edge cases) ; **medium** ailleurs.
- **Une phase à la fois**, validation du critère d'acceptation avant de continuer.
- Le **GIF de démo** (Phase 7) reste une action **manuelle** de ta part.
