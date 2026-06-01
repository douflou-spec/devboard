# demo.tape — Script VHS pour générer assets/demo.gif
# vhs version testée : 0.11.0
#
# ─── Commande ────────────────────────────────────────────────────────────────
#  vhs demo.tape          → produit assets/demo.gif
# ─────────────────────────────────────────────────────────────────────────────

Output assets/demo.gif

# ── Apparence ─────────────────────────────────────────────────────────────────
Set Theme         "Catppuccin Mocha"
Set FontSize      15
Set Width         1200
Set Height        680
Set Padding       20
Set BorderRadius  10
Set Framerate     24
Set PlaybackSpeed 1.0

# ── Scénario ──────────────────────────────────────────────────────────────────

# 1) Lancer le dashboard depuis ce repo git
Type "devboard"
Enter
Sleep 4s

# 2) Ajouter un premier todo
Type "a"
Sleep 800ms
Type "Publish devboard on GitHub"
Enter
Sleep 1500ms

# 3) Ajouter un deuxième todo
Type "a"
Sleep 800ms
Type "Record demo GIF"
Enter
Sleep 1500ms

# 4) Focus sur le panneau todos, naviguer et cocher
Tab
Sleep 400ms
Up
Sleep 300ms
Space
Sleep 1200ms

# 5) Rafraîchir tous les panneaux
Type "r"
Sleep 2500ms

# 6) Admirer le rendu
Sleep 2s

# 7) Quitter
Type "q"
Sleep 800ms
