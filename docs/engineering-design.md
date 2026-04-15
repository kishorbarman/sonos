# sonotui -- Engineering Design

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `textual` | >=0.50.0 | TUI framework (async, CSS-styled, built-in widgets) |
| `soco` | >=0.30.0 | Sonos UPnP discovery, control, event subscriptions |
| `tomli` | >=2.0 | TOML config parsing (Python <3.11 only) |
| `spotipy` | >=2.23.0 | Spotify search (Phase 2, optional) |

---

## Project Structure

```
sonotui/
  pyproject.toml
  docs/
    product-spec.md          # Product specification
    engineering-design.md    # This file
  src/sonotui/
    __init__.py
    __main__.py              # Entry point: python -m sonotui
    app.py                   # Main Textual App, reactive state, bindings
    config.py                # Config loading (~/.config/sonotui/config.toml)
    css/app.tcss             # Textual CSS layout
    core/
      speaker.py             # SpeakerState dataclass, QueueItem model
      discovery.py           # SoCo discover() in thread worker
      controller.py          # Facade over SoCo commands
      events.py              # UPnP event -> Textual message bridge
      queue_manager.py       # Queue operations
      spotify.py             # ShareLinkPlugin wrapper
    widgets/
      speaker_list.py        # Sidebar speaker list + groups + volume
      now_playing.py         # Track info + progress bar
      volume_bar.py          # Volume display
      queue_view.py          # Queue list
      group_panel.py         # Group display
    screens/
      main.py                # Main screen layout
      help.py                # Help overlay
      group_modal.py         # Group target picker
      add_uri_modal.py       # Spotify URI input
  tests/
    conftest.py              # Mock SoCo fixtures
    test_discovery.py
    test_controller.py
    test_events.py
```

---

## Architecture Decisions

### 1. SoCo is sync, Textual is async

Every SoCo call uses `@work(thread=True)`. Never call SoCo from the main Textual thread. The `call_from_thread` method bridges back to the UI thread.

### 2. Event-driven, not polling

Subscribe to UPnP `avTransport` and `renderingControl` events per speaker for real-time state updates. Only exceptions:
- 1-second progress bar timer (UPnP doesn't fire continuous position events)
- 30-second re-discovery sweep (detect new/offline speakers)

### 3. ShareLinkPlugin for Spotify

SoCo's `music_services` module has ongoing authentication issues with Spotify. The `ShareLinkPlugin` (`soco.plugins.sharelink`) works reliably for adding Spotify content to the queue and requires no API credentials. It accepts both `spotify:type:id` URIs and `open.spotify.com` URLs.

### 4. Centralized reactive state on App

`App.speakers: reactive[dict]` is the single source of truth. Widgets read from it; UPnP events update it. This prevents state drift between panels.

### 5. Group coordinators are control targets

Playback commands route to the group coordinator automatically. Volume can be adjusted per-speaker. The UI auto-selects the coordinator when any group member is selected for playback control.

---

## Key Classes and Data Flow

### Speaker State Model (`core/speaker.py`)

```python
@dataclass
class SpeakerState:
    uid: str                    # Unique Sonos speaker identifier
    name: str                   # Room name (e.g., "Living Room")
    ip: str                     # IP address
    is_coordinator: bool        # Whether this speaker is a group coordinator
    group_id: str               # Group identifier
    group_members: List[str]    # UIDs of speakers in same group
    transport_state: str        # PLAYING, PAUSED_PLAYBACK, STOPPED, TRANSITIONING
    track_title: str
    track_artist: str
    track_album: str
    track_uri: str
    track_duration: int         # seconds
    track_position: int         # seconds elapsed
    album_art_uri: str
    volume: int                 # 0-100
    muted: bool
    queue_size: int
    online: bool
```

### Data Flow: UPnP event -> UI update

```
Sonos Speaker --[UPnP event]--> SoCo callback (background thread)
  --> EventBridge parses event variables
  --> app.call_from_thread(post_message, SpeakerStateChanged)
  --> App.on_speaker_state_changed updates self.speakers[uid]
  --> Reactive watch triggers widget re-render
```

### Data Flow: User action -> speaker

```
Keypress --> Textual Binding --> @work(thread=True) controller.method(uid)
  --> SoCo sends UPnP command to speaker
  --> Speaker fires UPnP event
  --> (same event path as above updates UI)
```

No optimistic UI updates for most actions (waits for confirmed event from speaker). Exception: volume gets an optimistic update for responsiveness, reconciled when the event arrives.

### Event Bridge (`core/events.py`)

The most architecturally important module. Bridges SoCo's threaded UPnP event callbacks to Textual's async message system.

- Subscribes to `avTransport` (playback state, track info) and `renderingControl` (volume, mute) per speaker
- Uses `auto_renew=True` so subscriptions don't expire
- Callbacks parse event variables and post `SpeakerStateChanged` messages via `app.call_from_thread`

### Controller (`core/controller.py`)

Synchronous facade over SoCo device methods. All methods must be called from `@work(thread=True)` workers.

- Automatically routes playback commands to group coordinator
- Volume/mute operates on individual speakers
- `toggle_play` checks current transport state before sending play or pause
- Volume clamped to 0-100

### Progress Bar Timer

UPnP events fire on state changes (play/pause/track change), not continuously. The `NowPlaying` widget uses `set_interval(1.0)` to increment elapsed position by 1 second when transport state is PLAYING. Resets to authoritative value on each `avTransport` event.

---

## Spotify Integration

### Phase 1 (MVP): Play via share links

Uses `soco.plugins.sharelink.ShareLinkPlugin`. User provides a Spotify URI or URL (copied from Spotify app's "Share" menu). No API credentials needed.

Accepted formats:
- `spotify:track:4iV5W9uYEdYUVa79Axb7Rh`
- `spotify:album:XXXX`
- `spotify:playlist:XXXX`
- `https://open.spotify.com/track/XXXX`

### Phase 2: Search from TUI

Uses `spotipy` with Client Credentials flow. Requires user to configure `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`. Enables search, browse playlists, display track metadata. Results return Spotify URIs fed into Phase 1's ShareLinkPlugin.

---

## Error Handling

| Scenario | Response |
|---|---|
| Speaker goes offline | Mark as offline in state, dim in UI, skip in group ops, retry on next discovery cycle |
| SoCo command fails | Catch `SoCoException`, show toast via `self.notify()` |
| Invalid Spotify URI | Catch ShareLinkPlugin exception, show toast |
| No speakers found | Empty-state message in sidebar, auto-retry every 30s |
| Event subscription expires | `auto_renew=True`; if renewal fails, resubscribe on next discovery cycle |
| SoCo blocks event loop | All SoCo calls wrapped in `@work(thread=True)` workers |

---

## Build Order

1. Project scaffolding: `pyproject.toml`, package structure, entry point, empty App shell
2. `core/speaker.py` -- SpeakerState dataclass
3. `core/discovery.py` -- discover speakers in thread worker
4. `widgets/speaker_list.py` + `css/app.tcss` -- render discovered speakers
5. `core/controller.py` -- playback and volume commands
6. `core/events.py` -- UPnP event bridge for real-time updates
7. `widgets/now_playing.py` -- track info + progress bar
8. `widgets/volume_bar.py` -- volume display and control
9. `widgets/group_panel.py` + `screens/group_modal.py` -- grouping UI
10. `core/queue_manager.py` + `widgets/queue_view.py` -- queue display
11. `core/spotify.py` + `screens/add_uri_modal.py` -- Spotify URI input
12. `screens/help.py` -- help screen
13. Error handling pass -- toasts, offline states, retry logic

---

## Testing Strategy

### Unit tests (`pytest`)

- **`test_discovery.py`** -- time parsing, state building from mock devices, discovery with mocked `soco.discover()`
- **`test_controller.py`** -- all playback/volume/grouping operations, edge cases (clamping, unknown speakers)
- **`test_events.py`** -- subscription lifecycle, callback-to-Textual message bridging

### Mock fixtures

All tests use a shared `conftest.py` with mock SoCo devices that simulate realistic speaker state without requiring a real network.

### Widget tests (future)

Textual's built-in `App.run_test()` for simulated terminal testing of widget rendering and keyboard interactions.

---

## Verification Checklist

1. **Discovery**: Run `python -m sonotui` on same network as Sonos speakers. All speakers appear in sidebar within 5s.
2. **Playback**: Select a speaker, press Space. Play/pause toggles and Now Playing updates.
3. **Volume**: Press +/-. Volume bar updates and speaker volume changes audibly.
4. **Grouping**: Press `g`, select target. Speakers group. Press `u` to ungroup.
5. **Spotify**: Press `a`, paste a Spotify share link. Track appears in queue and plays.
6. **Resilience**: Unplug a speaker mid-session. It shows as offline, app doesn't crash.
7. **Tests**: `pytest tests/` -- all 25 tests pass.
