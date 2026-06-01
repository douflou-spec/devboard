# devboard

> **Your terminal homepage.** Weather, todos, calendar and git activity — all in one `devboard`.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/YOUR_USERNAME/devboard/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/devboard/actions)

---

<!-- Replace this block with your generated GIF once you have run `vhs demo.tape` -->
<!-- See "Recording the demo GIF" below for instructions -->
<!--
![devboard demo](assets/demo.gif)
-->

> 📸 **GIF placeholder** — generate `assets/demo.gif` with `vhs demo.tape` (see [Recording the demo GIF](#recording-the-demo-gif)).

---

## Features

- 🌤️ **Live weather** — temperature, conditions, wind, daily min/max. No API key needed (powered by [Open-Meteo](https://open-meteo.com)). Auto-refreshes every 15 min.
- 📅 **Month calendar** — today highlighted, ISO week number, updates at midnight.
- ✅ **Local todos** — keyboard-driven list, checked off with a spacebar, persisted as JSON. No account, no server.
- 🌿 **Git activity** — current branch, working-tree status and last 5 commits of the repo you launched from. Auto-refreshes every 30 s.
- ⚡ **Zero-config startup** — one command, sensible defaults, everything works offline except weather.
- 🎨 **Beautiful TUI** — four colour-coded panels, rounded borders, live clock in the header, built with [Textual](https://textual.textualize.io).

---

## Installation

```bash
pipx install devboard
```

> **Prerequisites:** Python 3.10+ and [`pipx`](https://pipx.pypa.io) (`pip install pipx`).

**Development install:**
```bash
git clone https://github.com/YOUR_USERNAME/devboard
cd devboard
pip install -e ".[dev]"
```

---

## Usage

```bash
devboard
```

Launch it from any directory. Launch it from **inside a git repo** to see the git activity panel populated with real data.

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| `a` | Add a new todo (opens input modal) |
| `Space` / `Enter` | Toggle the selected todo ✓ |
| `d` | Delete the selected todo |
| `↑` / `↓` | Navigate the todo list |
| `r` | Refresh all panels |
| `q` | Quit |

---

## Configuration

On first launch, devboard creates `~/.config/devboard/config.toml` automatically:

```toml
[weather]
city = "Paris"   # Any city name (English preferred for best geocoding results)

[todos]
path = "~/.config/devboard/todos.json"   # Where your todos are stored
```

**Change your city:**

```toml
# ~/.config/devboard/config.toml
[weather]
city = "Tokyo"
```

Then press `r` inside devboard to reload, or restart the app.

> The config file is never overwritten once created — your changes are always preserved.

---

## Why devboard?

Every morning I opened four tabs: a weather site, my calendar, a todo app, and `git log`. devboard collapses all of that into one terminal command. No browser, no subscriptions, no telemetry. Your todos live in a plain JSON file you own. The weather comes from a free, no-account API. It's the kind of tool that should have existed in your dotfiles already.

---

## Roadmap

- [ ] ICS calendar integration (Google Calendar, iCloud export)
- [ ] Multi-repo git panel
- [ ] Light / dark theme switcher
- [ ] System stats widget (CPU, RAM, disk)
- [ ] Desktop notifications for todo reminders
- [ ] `pipx` / Homebrew packaging

---

## Recording the demo GIF

The demo GIF is **not included in the repo** — it must be generated locally so it reflects the real running app (not a static screenshot).

### Prerequisites

1. Install [vhs](https://github.com/charmbracelet/vhs):
   ```bash
   # macOS
   brew install vhs

   # Linux (Debian/Ubuntu)
   sudo apt install vhs

   # Windows — via winget or scoop
   scoop install vhs
   ```

2. Make sure `devboard` is installed and in your `PATH`:
   ```bash
   pip install -e .
   devboard --help    # sanity check (Textual apps exit immediately with --help)
   ```

### Generate

```bash
# Run this from INSIDE a git repo that has some commits
# (so the git-activity panel is populated)
cd /your/project
vhs /path/to/devboard/demo.tape
```

This produces `assets/demo.gif`. Commit it, then **uncomment** the `![devboard demo]` line at the top of this README.

### Alternatively: asciinema

```bash
pip install asciinema
asciinema rec demo.cast
# ... interact with devboard ...
# Ctrl-D to stop recording

# Convert to GIF with agg (https://github.com/asciinema/agg)
agg demo.cast assets/demo.gif
```

---

## Contributing

Contributions are welcome!

```bash
git clone https://github.com/YOUR_USERNAME/devboard
cd devboard
pip install -e ".[dev]"
pytest -q          # all tests must pass
```

Please open an issue before submitting a large PR, so we can discuss the approach.

---

## License

MIT — see [LICENSE](LICENSE).
