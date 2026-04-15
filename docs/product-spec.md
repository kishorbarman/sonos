# sonotui -- Product Specification

## Overview

A terminal-based Sonos controller providing a rich, keyboard-driven interactive UI with real-time updates. Control playback, volume, speaker grouping, and queue management across multiple rooms -- all from the terminal. Spotify is the primary music source.

**Tech stack:** Python + Textual (TUI framework) + SoCo (Sonos UPnP library)

---

## MVP Features

| Feature | Description |
|---|---|
| **Speaker Discovery** | Auto-discover all Sonos speakers via UPnP. Show name, room, state, group membership. Re-scan every 30s. |
| **Now Playing** | Track title, artist, album, progress bar (1s tick), volume bar. Real-time updates via UPnP events. |
| **Playback Controls** | Play/pause, next, previous via keyboard. Targets group coordinator automatically. |
| **Volume Control** | Per-speaker and group volume. Mute/unmute. Visual bars. Step size configurable (default 5%). |
| **Speaker Grouping** | Join/unjoin speakers. Visual group display. Modal for selecting group target. |
| **Queue Management** | View current queue, highlight playing track, clear queue. |
| **Spotify Playback** | Paste Spotify URIs or share links to add to queue via SoCo's `ShareLinkPlugin`. No Spotify API key needed. |
| **Keyboard Navigation** | Full keyboard control. Tab between panels, shortcuts for all actions. |

## Phase 2 (Nice-to-Have)

- Spotify search (requires Spotipy + API credentials)
- ASCII album art (Pillow)
- Favorites/presets (saved group + playlist combos in config)
- Seek/scrub, queue reordering, sleep timer, EQ controls
- Party mode (group all speakers)

---

## UI Layout

```
+------------------------------------------------------------------+
|  sonotui                                            [H]elp  [Q]uit|
+------------------+-----------------------------------------------+
|  SPEAKERS        |  NOW PLAYING                                  |
|  > Living Room * |  Track: Song Title                            |
|    Kitchen       |  Artist: Artist Name                          |
|    Bedroom       |  Album: Album Name                            |
|    Office        |  [====>-----------] 1:23 / 3:45               |
|                  |  Vol: [=========>-] 72%                        |
|  GROUPS          |-----------------------------------------------+
|  Living Room (c) |  QUEUE                                        |
|    + Kitchen     |  1. Previous Track - Artist                   |
|  Bedroom (solo)  |  2. Current Track  - Artist    <-- playing    |
|  Office (solo)   |  3. Next Track     - Artist                   |
|                  |  4. Another Track  - Artist                   |
|  VOLUME          |                                               |
|  Living Room  72%|                                               |
|  Kitchen      65%|                                               |
+------------------+-----------------------------------------------+
| [Space] Play/Pause  [N]ext  [P]rev  [+/-] Vol  [G]roup  [U]ngroup|
+------------------------------------------------------------------+
```

### Layout Structure

- **Left sidebar** (fixed width ~28 cols): Speaker list, group view, per-speaker volume bars
- **Top-right panel**: Now Playing with track info and progress bar
- **Bottom-right panel**: Queue list
- **Header**: App title and status
- **Footer**: Keyboard shortcut hints

---

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `Space` | Play/pause |
| `n` / `p` | Next / previous track |
| `+` / `-` | Volume up / down |
| `m` | Mute toggle |
| `Up/Down` | Navigate lists |
| `Tab` | Cycle panels |
| `g` / `u` | Group / ungroup speaker |
| `a` | Add Spotify URI (opens input) |
| `c` | Clear queue |
| `1-9` | Quick-select speaker by index |
| `q` | Quit |
| `?` | Help screen |

---

## User Setup

### Requirements

- Python 3.9+
- Same Wi-Fi network as Sonos speakers
- Spotify app (for copying share links/URIs)

### Running

```bash
pip install -e .
python -m sonotui
```

### Configuration (optional)

`~/.config/sonotui/config.toml`:

```toml
[preferences]
volume_step = 5
discovery_interval = 30
default_speaker = "Living Room"

[spotify]
# Phase 2: needed for search functionality
client_id = "..."
client_secret = "..."

[[presets]]
name = "Morning Jazz"
spotify_uri = "spotify:playlist:37i9dQZF1DX0SM0LYsmbMT"
speakers = ["Living Room", "Kitchen"]
```
