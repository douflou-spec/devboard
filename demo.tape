# demo.tape — VHS script to generate assets/demo.gif
# Tested with vhs v0.10/0.11
#
# ─── Prerequisites ────────────────────────────────────────────────────────────
#  1. Install vhs     → https://github.com/charmbracelet/vhs#installation
#  2. Activate venv   → source .venv/bin/activate       (Mac/Linux)
#                       .\.venv\Scripts\Activate.ps1    (Windows — use WSL)
#  3. Verify:            devboard  (app should launch; press q to exit)
#  4. Run from a git repo with some commits (fills the git panel)
#
# ─── Command ─────────────────────────────────────────────────────────────────
#  vhs demo.tape          → outputs assets/demo.gif   (be patient ~25 s)
# ─────────────────────────────────────────────────────────────────────────────

Output assets/demo.gif

# ── Terminal appearance ────────────────────────────────────────────────────────
Set Theme         "Catppuccin Mocha"
Set FontSize      15
Set Width         1200
Set Height        680
Set Padding       20
Set BorderRadius  10
Set Framerate     24
Set PlaybackSpeed 1.0

# ── Recording script ──────────────────────────────────────────────────────────

# 1) Launch the dashboard
Type "devboard"
Enter
Sleep 4s

# 2) Add a first todo
Type "a"
Sleep 800ms
Type "Publish devboard on GitHub"
Enter
Sleep 1500ms

# 3) Add a second todo
Type "a"
Sleep 800ms
Type "Record demo GIF"
Enter
Sleep 1500ms

# 4) Focus the todos panel, navigate and check an item
Tab
Sleep 400ms
Up
Sleep 300ms
Space
Sleep 1200ms

# 5) Refresh all panels
Type "r"
Sleep 2500ms

# 6) Let the final render breathe
Sleep 2s

# 7) Quit cleanly
Type "q"
Sleep 800ms
