# sonotui

A terminal UI controller for Sonos speakers. Control playback, volume, speaker grouping, and queue management across multiple rooms -- all from the keyboard.

```
+------------------+-----------------------------------------------+
|  SPEAKERS        |  NOW PLAYING                                  |
|  > Living Room * |  Track: Bohemian Rhapsody                     |
|    Kitchen       |  Artist: Queen                                |
|    Bedroom       |  Album: A Night at the Opera                  |
|                  |  [====>-----------] 1:23 / 5:55               |
|  GROUPS          |  Vol: [=========>-] 72%                        |
|  Living Room (c) |-----------------------------------------------+
|    + Kitchen     |  QUEUE                                        |
|  Bedroom (solo)  |  1. Bohemian Rhapsody - Queen   <-- playing   |
|                  |  2. Don't Stop Me Now - Queen                  |
|  VOLUME          |  3. Somebody to Love - Queen                   |
|  Living Room  72%|                                               |
|  Kitchen      65%|                                               |
+------------------+-----------------------------------------------+
```

## Features

- **Auto-discovery** of Sonos speakers on your local network via UPnP
- **Real-time updates** via event subscriptions (not polling)
- **Playback controls** -- play/pause, next, previous
- **Volume control** -- per-speaker and group, with mute toggle
- **Speaker grouping** -- join and unjoin speakers across rooms
- **Queue management** -- view current queue, clear queue
- **Spotify playback** -- paste any Spotify URI or share link to add to queue (no API key needed)
- **Keyboard-driven** -- every action has a shortcut

## Requirements

- Python 3.9+
- Sonos speakers on the same Wi-Fi network

## Install

```bash
git clone <repo-url>
cd sonos
pip install -e .
```

## Run

```bash
python -m sonotui
```

Speakers are discovered automatically on startup.

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `Space` | Play / pause |
| `n` | Next track |
| `p` | Previous track |
| `+` / `=` | Volume up |
| `-` | Volume down |
| `m` | Mute / unmute |
| `Up` / `Down` | Navigate lists |
| `Tab` | Cycle between panels |
| `g` | Group selected speaker with another |
| `u` | Ungroup selected speaker |
| `a` | Add Spotify URI to queue |
| `c` | Clear queue |
| `?` | Help screen |
| `q` | Quit |

## Spotify

Press `a` and paste a Spotify URI or share link. Supported formats:

```
spotify:track:4iV5W9uYEdYUVa79Axb7Rh
spotify:album:6wCttLq0ADzkPgtRnUihLV
spotify:playlist:37i9dQZF1DX0SM0LYsmbMT
https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh
```

Copy these from the Spotify app via Share > Copy Link. No Spotify API credentials are needed -- this uses SoCo's ShareLinkPlugin which works entirely over the local network.

## Configuration (optional)

Create `~/.config/sonotui/config.toml`:

```toml
[preferences]
volume_step = 5          # Volume change per keypress (default 5%)
discovery_interval = 30  # Speaker re-scan interval in seconds
default_speaker = "Living Room"
```

## How It Works

sonotui communicates directly with Sonos speakers over your local network using the UPnP/SOAP protocol via the [SoCo](https://github.com/SoCo/SoCo) library. No cloud services, no accounts, no API keys.

- **Discovery**: UPnP multicast finds all speakers on the LAN
- **Control**: Commands are sent directly to each speaker
- **Events**: Speakers push state changes (track change, volume, play/pause) to the app in real-time via UPnP subscriptions
- **UI**: Built with [Textual](https://textual.textualize.io/), a modern Python TUI framework

## Tests

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

## Project Structure

```
src/sonotui/
  app.py              # Main application, reactive state, key bindings
  config.py           # Configuration loading
  core/
    speaker.py        # Speaker state model
    discovery.py      # UPnP speaker discovery
    controller.py     # Playback, volume, grouping commands
    events.py         # UPnP event -> UI bridge
    spotify.py        # Spotify URI handling
  widgets/            # UI components (speaker list, now playing, queue)
  screens/            # Modal screens (help, group picker, URI input)
```

See [docs/product-spec.md](docs/product-spec.md) and [docs/engineering-design.md](docs/engineering-design.md) for full specifications.
