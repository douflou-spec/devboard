# demo.tape — Script VHS pour générer assets/demo.gif
#
# Documentation VHS : https://github.com/charmbracelet/vhs
#
# ─── Prérequis ───────────────────────────────────────────────────────────────
#  1. Installer vhs    → https://github.com/charmbracelet/vhs#installation
#  2. Installer devboard dans le PATH :
#       pip install -e .   (depuis la racine du projet)
#  3. Lancer depuis un dossier QUI EST un repo git avec des commits
#     (pour que le panneau "activité git" soit bien rempli)
#
# ─── Commande ────────────────────────────────────────────────────────────────
#  vhs demo.tape
#  → Produit : assets/demo.gif
#
# ─── Note Windows ────────────────────────────────────────────────────────────
#  Sur Windows, vhs nécessite WSL2 ou un terminal compatible ANSI.
#  Recommandé : lancer depuis Git Bash ou WSL2.
# ─────────────────────────────────────────────────────────────────────────────

Output assets/demo.gif

# ── Apparence du terminal enregistré ─────────────────────────────────────────
Set Theme         "Catppuccin Mocha"
Set FontSize      15
Set Width         1200
Set Height        680
Set Padding       20
Set BorderRadius  10
Set Framerate     24
Set PlaybackSpeed 1.0

# ── Scénario ──────────────────────────────────────────────────────────────────

# 1) Partir d'un prompt propre et lancer le dashboard
Hide
Type "cd $(git rev-parse --show-toplevel 2>/dev/null || echo .)"
Enter
Show

Type "devboard"
Enter

# Laisser l'UI s'afficher et la météo se charger (appel réseau ~2 s)
Sleep 4s

# 2) Ajouter un premier todo via la modale (touche "a" globale)
#    La modale s'ouvre par-dessus le dashboard
Type "a"
Sleep 800ms
Type "Publish devboard on GitHub"
Enter
Sleep 1500ms

# 3) Ajouter un deuxième todo pour montrer la liste
Type "a"
Sleep 800ms
Type "Record demo GIF"
Enter
Sleep 1500ms

# 4) Naviguer jusqu'au premier todo et le cocher
#    Note : après la modal, le focus peut être sur l'app.
#    Tab donne le focus au premier widget focusable (TodosWidget).
Key tab
Sleep 500ms
# Le curseur est sur le dernier todo ajouté (index le plus bas = le nouveau).
# Remonter d'une ligne pour sélectionner "Publish devboard on GitHub"
Key up
Sleep 300ms
# Cocher avec Espace
Key space
Sleep 1200ms

# 5) Rafraîchir tous les panneaux (météo + git + calendrier)
Type "r"
Sleep 2500ms

# 6) Pause finale pour admirer le rendu complet
Sleep 2s

# 7) Quitter proprement
Type "q"
Sleep 800ms
