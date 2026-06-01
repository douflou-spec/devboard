# PLAN — `devboard` : Dashboard TUI pour développeurs

> **Pour l'agent exécutant ce plan :** ce document est complet et autonome. Exécute les
> phases dans l'ordre. Après chaque phase, vérifie le critère d'acceptation avant de passer
> à la suivante. N'invente pas d'architecture : tout est spécifié ici. Si une commande
> échoue, corrige la cause racine puis relance la vérification de la phase.

---

## 0. Vue d'ensemble

**But :** un dashboard de terminal qui affiche en un seul écran (lancé via une commande) :
- 🌤️ **Météo** (ville configurable)
- 📅 **Calendrier / agenda du jour**
- ✅ **Todos** (locaux, fichier JSON)
- 🌿 **Activité git** du repo courant (branche, statut, derniers commits)

**Stack :** Python 3.10+ · [Textual](https://textual.textualize.io/) (TUI) · `httpx` (HTTP async) · `rich`.

**Argument de vente (hook) :** rendu visuel soigné → screenshots/GIF dans le README = stars GitHub.

**Principe directeur :** *local-first, zéro inscription, zéro clé obligatoire.* La météo
utilise une API gratuite sans clé (Open-Meteo). Tout le reste est local. Le projet doit
tourner immédiatement après `pip install -e .` + la commande de lancement.

---

## 1. Structure de fichiers cible

```
devboard/
├── README.md
├── pyproject.toml
├── LICENSE                  (MIT)
├── .gitignore
├── devboard/
│   ├── __init__.py
│   ├── app.py               # App Textual principale + layout
│   ├── config.py            # chargement/écriture config (~/.config/devboard/config.toml)
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── weather.py       # widget météo
│   │   ├── calendar.py      # widget agenda du jour
│   │   ├── todos.py         # widget todos (ajout/coché/suppression)
│   │   └── gitactivity.py   # widget activité git
│   ├── services/
│   │   ├── __init__.py
│   │   ├── weather_api.py   # appel Open-Meteo (geocoding + forecast)
│   │   ├── git_service.py   # wrappers subprocess git
│   │   └── todo_store.py    # CRUD todos sur fichier JSON
│   └── styles/
│       └── app.tcss         # styles Textual (CSS-like)
├── tests/
│   ├── test_todo_store.py
│   ├── test_git_service.py
│   └── test_weather_api.py
└── assets/
    └── (screenshots/GIF ajoutés à la fin)
```

---

## 2. Dépendances & outils

`pyproject.toml` (build avec `setuptools` ou `hatchling`) :

```toml
[project]
name = "devboard"
version = "0.1.0"
description = "A terminal dashboard for developers: weather, calendar, todos, git activity."
requires-python = ">=3.10"
dependencies = [
    "textual>=0.60",
    "httpx>=0.27",
    "rich>=13.0",
]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-asyncio>=0.23", "respx>=0.21"]

[project.scripts]
devboard = "devboard.app:main"
```

Commande de lancement finale (le « one npm start » équivalent) : **`devboard`**.

---

## 3. Phases d'implémentation

> Travaille phase par phase. Chaque phase a un **Livrable** et un **Critère d'acceptation**.

### Phase 1 — Scaffolding & config

**Livrable :**
- Arborescence ci-dessus créée (fichiers vides ou stubs).
- `pyproject.toml`, `.gitignore` (Python standard), `LICENSE` (MIT), `README.md` (titre + 1 phrase).
- `config.py` : lit/écrit `~/.config/devboard/config.toml`. Crée un fichier par défaut au
  premier lancement avec :
  ```toml
  [weather]
  city = "Paris"

  [todos]
  path = "~/.config/devboard/todos.json"
  ```
- Utilise `tomllib` (lecture, stdlib 3.11+) ou `tomli` en fallback ; écriture via génération
  de texte simple (pas besoin de lib d'écriture TOML).

**Critère d'acceptation :** `python -c "import devboard.config"` fonctionne et crée le fichier
de config par défaut s'il n'existe pas.

---

### Phase 2 — Services (logique pure, testable sans UI)

Implémente d'abord la logique métier, **isolée de Textual**, pour pouvoir la tester unitairement.

#### `services/todo_store.py`
- Classe `TodoStore(path)`.
- Méthodes : `list() -> list[dict]`, `add(text) -> dict`, `toggle(id)`, `remove(id)`.
- Format d'un todo : `{"id": <int>, "text": str, "done": bool, "created": ISO8601}`.
- Persistance JSON atomique (écrire dans un fichier temporaire puis `os.replace`).

#### `services/git_service.py`
- Fonctions utilisant `subprocess.run(["git", ...])` avec `cwd` = repo courant :
  - `current_branch() -> str | None`
  - `status_summary() -> dict` (nb fichiers modifiés / ajoutés / non suivis)
  - `recent_commits(n=5) -> list[dict]` (hash court, message, auteur, date relative) via
    `git log -n N --pretty=format:%h|%s|%an|%ar`
  - `is_git_repo() -> bool`
- **Robustesse :** si pas un repo git ou git absent, retourner des valeurs vides/None sans crash.

#### `services/weather_api.py`
- API : **Open-Meteo** (gratuite, sans clé).
  1. Geocoding : `https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1`
  2. Forecast : `https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&timezone=auto`
- `async def get_weather(city) -> dict | None` avec `httpx.AsyncClient`, timeout 10s.
- Mapper `weather_code` (codes WMO) vers un emoji + label (ex. 0 → ☀️ « Clair »). Fournir un
  dict de mapping pour les codes principaux (0,1,2,3,45,48,51,61,71,80,95...).
- Gérer offline/erreur réseau → retourner `None` (le widget affichera « indisponible »).

**Critère d'acceptation :** les 3 modules s'importent et fonctionnent en isolation ; tests
unitaires de Phase 6 passeront dessus.

---

### Phase 3 — App Textual & layout

#### `app.py`
- Classe `DevBoardApp(App)`.
- `CSS_PATH = "styles/app.tcss"`.
- Layout en grille 2×2 (4 widgets), via un conteneur `Grid` ou des `Horizontal`/`Vertical`.
- Bindings clavier :
  - `q` → quitter
  - `r` → rafraîchir tous les widgets
  - `a` → ajouter un todo (ouvre un `Input`)
  - `?` → aide (optionnel)
- `def main():` → `DevBoardApp().run()` (point d'entrée du script `devboard`).
- Un header (`Header`) avec titre + horloge, et un `Footer` affichant les raccourcis.

#### `styles/app.tcss`
- Grille 2 colonnes / 2 lignes, bordures arrondies (`border: round`), titres de panneaux,
  couleurs cohérentes (thème sombre par défaut). Soigner l'esthétique : **c'est le hook du projet.**

**Critère d'acceptation :** `devboard` lance une UI avec 4 panneaux bordés et le footer des
raccourcis ; `q` quitte proprement.

---

### Phase 4 — Widgets

Chaque widget est une sous-classe d'un conteneur Textual (`Static`/`Widget`) avec une méthode
`refresh_data()` (sync ou `async`) qui recharge ses données depuis le service correspondant et
met à jour l'affichage. Utiliser `set_interval` pour l'auto-refresh.

- **`widgets/weather.py`** — appelle `weather_api.get_weather`. Auto-refresh toutes les 15 min.
  Affiche : ville, emoji+condition, temp actuelle, min/max du jour, vent. Si `None` → « Météo
  indisponible (hors ligne ?) ».
- **`widgets/calendar.py`** — agenda du jour. **MVP :** afficher la date du jour, le jour de la
  semaine, le numéro de semaine, et un mini-calendrier du mois (via `calendar.month()` stdlib),
  jour courant surligné. (Intégration ICS = amélioration future, voir §7.)
- **`widgets/todos.py`** — liste interactive. Touches : `space`/`enter` pour cocher la ligne
  sélectionnée, `d` pour supprimer, `a` (global) pour ajouter. Utilise un `ListView`/`DataTable`.
  Persiste via `TodoStore`.
- **`widgets/gitactivity.py`** — branche courante + résumé statut + table des 5 derniers commits.
  Si pas dans un repo git → « Pas de dépôt git détecté ». Auto-refresh toutes les 30 s.

**Critère d'acceptation :** les 4 panneaux affichent des données réelles ; ajouter/cocher un
todo persiste après redémarrage ; le panneau git reflète le repo courant.

---

### Phase 5 — Interactions & polish UX

- Spinner/indicateur « chargement… » pour la météo pendant l'appel réseau (async, ne bloque pas l'UI).
- Gestion d'erreurs partout : un service KO ne doit jamais crasher l'app, juste afficher un état dégradé.
- Notification Textual (`self.notify(...)`) sur ajout de todo / refresh manuel.
- Vérifier le rendu sur terminal étroit (responsive : la grille reste lisible).

**Critère d'acceptation :** couper le réseau ne crashe pas l'app ; lancer hors d'un repo git ne
crashe pas ; toutes les actions clavier répondent.

---

### Phase 6 — Tests

- `tests/test_todo_store.py` : add/list/toggle/remove + persistance (tmp_path).
- `tests/test_git_service.py` : créer un repo git temporaire (subprocess) et vérifier branch/commits ;
  vérifier le comportement « pas un repo ».
- `tests/test_weather_api.py` : mocker les réponses HTTP avec `respx` ; tester le mapping des codes
  WMO et le cas erreur réseau → `None`.
- Lancer : `pytest -q`. Tous les tests doivent passer.

**Critère d'acceptation :** `pytest` vert.

---

### Phase 7 — README & assets (LE HOOK)

C'est la phase qui rapporte les stars — **ne pas la bâcler.**

`README.md` doit contenir, dans cet ordre :
1. Titre + tagline percutante + badges (Python version, licence, CI si présente).
2. **Un GIF ou screenshot en haut** (placeholder `assets/demo.gif` à remplacer — voir note ci-dessous).
3. Liste des features avec emojis.
4. **Installation en une commande :** `pipx install devboard` (ou `pip install -e .` en dev).
5. **Usage :** `devboard` + tableau des raccourcis clavier.
6. Configuration (chemin du `config.toml`, options).
7. « Pourquoi » / motivation (1 court paragraphe).
8. Roadmap (cases à cocher : intégration ICS, support multi-repos, thèmes, etc.).
9. Contribution + Licence.

> **Note capture d'écran :** l'agent ne peut pas générer le GIF lui-même de façon fiable.
> Laisse un placeholder `assets/demo.gif` et **indique explicitement à l'utilisateur** comment
> le produire : lancer `devboard` puis enregistrer avec [`vhs`](https://github.com/charmbracelet/vhs)
> (recommandé, reproductible) ou [`asciinema`](https://asciinema.org/) + `agg`. Fournir un fichier
> `demo.tape` exemple pour `vhs` si possible.

**Critère d'acceptation :** README complet, instructions d'install testées, placeholder d'asset en place.

---

### Phase 8 — Publication GitHub

- `git init` (si nécessaire), commit initial propre.
- Ajouter un workflow CI minimal `.github/workflows/ci.yml` : install + `pytest` sur 3.10/3.11/3.12.
- (Optionnel) `.github/workflows/publish.yml` pour publier sur PyPI sur tag.
- Vérifier que `pipx install git+<repo>` fonctionne depuis zéro.

**Critère d'acceptation :** repo clonable, CI verte, `devboard` lançable après install propre.

---

## 4. Ordre de travail recommandé (résumé pour agent léger)

1. Phase 1 — scaffolding + config ✅
2. Phase 2 — services (todo, git, weather) + **écris les tests Phase 6 au fur et à mesure**
3. Phase 3 — app + layout + styles
4. Phase 4 — les 4 widgets branchés sur les services
5. Phase 5 — polish & robustesse
6. Phase 6 — finaliser les tests, `pytest` vert
7. Phase 7 — README + assets
8. Phase 8 — publication

## 5. Règles invariantes (à respecter dans tout le code)

- **Aucune clé API obligatoire.** La météo doit marcher sans configuration.
- **Aucun crash en cas d'erreur** (réseau coupé, pas de repo git, fichier config absent).
- **Logique métier séparée de l'UI** (services testables sans Textual).
- **Persistance atomique** des todos.
- Style de code : type hints partout, fonctions courtes, docstrings concises.

## 6. Choix techniques figés (ne pas reconsidérer)

| Sujet            | Décision                                  |
|------------------|-------------------------------------------|
| Langage          | Python ≥ 3.10                             |
| Framework TUI    | Textual                                   |
| HTTP             | httpx (async)                             |
| API météo        | Open-Meteo (sans clé)                     |
| Stockage todos   | JSON local                                |
| Config           | TOML dans `~/.config/devboard/`           |
| Tests            | pytest (+ respx pour le mock HTTP)        |
| Licence          | MIT                                       |
| Commande lancement | `devboard`                              |

## 7. Améliorations futures (hors MVP — ne PAS implémenter maintenant)

- Intégration calendrier ICS (Google Calendar export / fichier `.ics`).
- Support multi-repos pour l'activité git.
- Thèmes (clair/sombre, sélecteur).
- Widget système (CPU/RAM) optionnel.
- Packaging PyPI + Homebrew.
