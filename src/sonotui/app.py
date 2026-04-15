"""Main Textual application for sonotui."""

from __future__ import annotations

import logging
from typing import Dict, List, Optional

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.widgets import Header, Footer
from textual import work

from sonotui.config import Config, load_config
from sonotui.core.controller import SonosController
from sonotui.core.discovery import build_speaker_state, discover_speakers, _parse_time
from sonotui.core.events import EventBridge, SpeakerStateChanged
from sonotui.core.speaker import QueueItem, SpeakerState
from sonotui.screens.add_uri_modal import AddUriModal, SpotifyUriSubmitted
from sonotui.screens.group_modal import GroupModal, GroupTargetSelected
from sonotui.screens.help import HelpScreen
from sonotui.widgets.now_playing import NowPlaying
from sonotui.widgets.queue_view import QueueView
from sonotui.widgets.speaker_list import SpeakerList, SpeakerSelected

log = logging.getLogger(__name__)


class SonotuiApp(App):
    """Sonos terminal controller."""

    TITLE = "sonotui"
    CSS_PATH = "css/app.tcss"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("question_mark", "help", "Help"),
        Binding("space", "toggle_play", "Play/Pause", priority=True),
        Binding("n", "next_track", "Next"),
        Binding("p", "prev_track", "Prev"),
        Binding("plus,equal", "volume_up", "Vol+"),
        Binding("minus", "volume_down", "Vol-"),
        Binding("m", "mute", "Mute"),
        Binding("g", "group", "Group"),
        Binding("u", "ungroup", "Ungroup"),
        Binding("a", "add_uri", "Add URI"),
        Binding("c", "clear_queue", "Clear Queue"),
    ]

    speakers: reactive[dict] = reactive(dict)
    selected_uid: reactive[str] = reactive("")
    queue_items: reactive[list] = reactive(list)

    def __init__(self) -> None:
        super().__init__()
        self._config: Config = load_config()
        self._devices: Dict[str, "soco.SoCo"] = {}
        self._controller: Optional[SonosController] = None
        self._event_bridge: Optional[EventBridge] = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield SpeakerList(id="sidebar")
            with Vertical(id="main-content"):
                yield NowPlaying(id="now-playing")
                yield QueueView(id="queue-view")
        yield Footer()

    def on_mount(self) -> None:
        self._event_bridge = EventBridge(self)
        self._run_discovery()
        self.set_interval(self._config.discovery_interval, self._run_discovery)

    @work(thread=True)
    def _run_discovery(self) -> None:
        """Discover speakers in a background thread."""
        try:
            devices = discover_speakers()
        except Exception:
            log.warning("Discovery failed", exc_info=True)
            return

        if not devices:
            return

        self._devices = devices
        if self._controller is None:
            self._controller = SonosController(devices)
        else:
            self._controller.update_devices(devices)

        # Build state for all speakers
        new_states: Dict[str, SpeakerState] = {}
        for uid, device in devices.items():
            new_states[uid] = build_speaker_state(device)

        # Subscribe to events
        if self._event_bridge:
            self._event_bridge.subscribe_all(devices)

        self.call_from_thread(self._apply_discovery, new_states)

    def _apply_discovery(self, new_states: Dict[str, SpeakerState]) -> None:
        """Apply discovered speaker states to the reactive dict (main thread)."""
        self.speakers = new_states

        # Auto-select first speaker if none selected
        if not self.selected_uid and new_states:
            first_uid = next(iter(sorted(new_states.keys(), key=lambda u: new_states[u].name)))
            self.selected_uid = first_uid

        # Load queue for selected speaker
        if self.selected_uid:
            self._refresh_queue()

    def watch_speakers(self, speakers: dict) -> None:
        """Push speaker state to the sidebar widget."""
        try:
            sidebar = self.query_one("#sidebar", SpeakerList)
            sidebar.speakers = dict(speakers)
            sidebar.selected_uid = self.selected_uid
        except Exception:
            pass

    def watch_selected_uid(self, uid: str) -> None:
        """Update widgets when selected speaker changes."""
        self._update_now_playing()
        self._refresh_queue()
        try:
            sidebar = self.query_one("#sidebar", SpeakerList)
            sidebar.selected_uid = uid
        except Exception:
            pass

    def watch_queue_items(self, items: list) -> None:
        """Push queue to the queue view widget."""
        try:
            qv = self.query_one("#queue-view", QueueView)
            qv.queue = list(items)
            state = self.speakers.get(self.selected_uid)
            if state:
                qv.current_track_uri = state.track_uri
        except Exception:
            pass

    def _update_now_playing(self) -> None:
        state = self.speakers.get(self.selected_uid)
        try:
            np = self.query_one("#now-playing", NowPlaying)
            np.speaker = state
        except Exception:
            pass

    @work(thread=True)
    def _refresh_queue(self) -> None:
        """Fetch queue for selected speaker in background."""
        if not self._controller or not self.selected_uid:
            return
        try:
            items = self._controller.get_queue(self.selected_uid)
            self.call_from_thread(setattr, self, "queue_items", items)
        except Exception:
            log.debug("Failed to refresh queue", exc_info=True)

    # --- Event handling ---

    def on_speaker_state_changed(self, event: SpeakerStateChanged) -> None:
        """Handle UPnP event from a speaker."""
        uid = event.uid
        state = self.speakers.get(uid)
        if state is None:
            return

        if event.event_type == "transport":
            self._handle_transport_event(state, event.variables)
        elif event.event_type == "rendering":
            self._handle_rendering_event(state, event.variables)

        # Trigger reactive update
        updated = dict(self.speakers)
        updated[uid] = state
        self.speakers = updated

        if uid == self.selected_uid:
            self._update_now_playing()
            if event.event_type == "transport":
                self._refresh_queue()

    def _handle_transport_event(self, state: SpeakerState, variables: dict) -> None:
        transport_state = variables.get("transport_state")
        if transport_state:
            state.transport_state = transport_state

        track_meta = variables.get("current_track_meta_data")
        if track_meta and hasattr(track_meta, "title"):
            state.track_title = getattr(track_meta, "title", state.track_title)
            state.track_artist = getattr(track_meta, "creator", state.track_artist)
            state.track_album = getattr(track_meta, "album", state.track_album)
            if hasattr(track_meta, "album_art_uri"):
                state.album_art_uri = track_meta.album_art_uri

        track_uri = variables.get("current_track_uri")
        if track_uri:
            state.track_uri = str(track_uri)

        track_duration = variables.get("current_track_duration")
        if track_duration:
            state.track_duration = _parse_time(str(track_duration))

        rel_time = variables.get("relative_time_position")
        if rel_time:
            state.track_position = _parse_time(str(rel_time))

    def _handle_rendering_event(self, state: SpeakerState, variables: dict) -> None:
        volume = variables.get("volume")
        if volume is not None:
            try:
                vol_dict = volume.get("Master", {}) if isinstance(volume, dict) else {}
                state.volume = int(vol_dict.get("val", state.volume)) if vol_dict else int(volume)
            except (ValueError, TypeError, AttributeError):
                pass

        mute = variables.get("mute")
        if mute is not None:
            try:
                mute_dict = mute.get("Master", {}) if isinstance(mute, dict) else {}
                val = mute_dict.get("val", mute) if mute_dict else mute
                state.muted = str(val) == "1" or val is True
            except (AttributeError, TypeError):
                pass

    # --- Speaker selection ---

    def on_speaker_selected(self, event: SpeakerSelected) -> None:
        self.selected_uid = event.uid

    # --- Actions ---

    @work(thread=True)
    def action_toggle_play(self) -> None:
        if not self._controller or not self.selected_uid:
            self.call_from_thread(self.notify, "No speaker selected", severity="warning")
            return
        try:
            self._controller.toggle_play(self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Play/pause failed: {e}", severity="error")

    @work(thread=True)
    def action_next_track(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            self._controller.next_track(self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Next failed: {e}", severity="error")

    @work(thread=True)
    def action_prev_track(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            self._controller.previous_track(self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Previous failed: {e}", severity="error")

    @work(thread=True)
    def action_volume_up(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            new_vol = self._controller.adjust_volume(self.selected_uid, self._config.volume_step)
            # Optimistic UI update for responsiveness
            state = self.speakers.get(self.selected_uid)
            if state:
                state.volume = new_vol
                self.call_from_thread(self._trigger_speaker_update, self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Volume failed: {e}", severity="error")

    @work(thread=True)
    def action_volume_down(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            new_vol = self._controller.adjust_volume(self.selected_uid, -self._config.volume_step)
            state = self.speakers.get(self.selected_uid)
            if state:
                state.volume = new_vol
                self.call_from_thread(self._trigger_speaker_update, self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Volume failed: {e}", severity="error")

    @work(thread=True)
    def action_mute(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            new_mute = self._controller.toggle_mute(self.selected_uid)
            state = self.speakers.get(self.selected_uid)
            if state:
                state.muted = new_mute
                self.call_from_thread(self._trigger_speaker_update, self.selected_uid)
        except Exception as e:
            self.call_from_thread(self.notify, f"Mute failed: {e}", severity="error")

    def _trigger_speaker_update(self, uid: str) -> None:
        """Force reactive update after optimistic state change."""
        updated = dict(self.speakers)
        self.speakers = updated
        if uid == self.selected_uid:
            self._update_now_playing()

    def action_group(self) -> None:
        if not self.selected_uid or not self.speakers:
            self.notify("No speaker selected", severity="warning")
            return
        self.push_screen(
            GroupModal(self.selected_uid, dict(self.speakers)),
            callback=self._handle_group_result,
        )

    def _handle_group_result(self, result) -> None:
        if isinstance(result, GroupTargetSelected):
            self._do_group(result.source_uid, result.target_uid)

    @work(thread=True)
    def _do_group(self, source_uid: str, target_uid: str) -> None:
        if not self._controller:
            return
        try:
            self._controller.join(source_uid, target_uid)
            self.call_from_thread(
                self.notify,
                f"Grouped {self.speakers.get(source_uid, SpeakerState(uid='', name='?', ip='')).name} "
                f"with {self.speakers.get(target_uid, SpeakerState(uid='', name='?', ip='')).name}",
            )
        except Exception as e:
            self.call_from_thread(self.notify, f"Group failed: {e}", severity="error")

    @work(thread=True)
    def action_ungroup(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            self._controller.unjoin(self.selected_uid)
            name = self.speakers.get(self.selected_uid, SpeakerState(uid="", name="?", ip="")).name
            self.call_from_thread(self.notify, f"Ungrouped {name}")
        except Exception as e:
            self.call_from_thread(self.notify, f"Ungroup failed: {e}", severity="error")

    def action_add_uri(self) -> None:
        if not self.selected_uid:
            self.notify("No speaker selected", severity="warning")
            return
        self.push_screen(AddUriModal(), callback=self._handle_uri_result)

    def _handle_uri_result(self, result) -> None:
        if isinstance(result, SpotifyUriSubmitted):
            self._do_add_uri(result.uri)

    @work(thread=True)
    def _do_add_uri(self, uri: str) -> None:
        if not self.selected_uid or not self._devices:
            return
        try:
            from sonotui.core.spotify import add_spotify_to_queue
            device = self._devices.get(self.selected_uid)
            if not device:
                self.call_from_thread(self.notify, "Speaker not found", severity="error")
                return
            # Target the group coordinator
            group = device.group
            coord = group.coordinator if group else device
            add_spotify_to_queue(coord, uri)
            self.call_from_thread(self.notify, "Added to queue")
            self.call_from_thread(self._refresh_queue)
        except Exception as e:
            self.call_from_thread(self.notify, f"Failed to add URI: {e}", severity="error")

    @work(thread=True)
    def action_clear_queue(self) -> None:
        if not self._controller or not self.selected_uid:
            return
        try:
            self._controller.clear_queue(self.selected_uid)
            self.call_from_thread(self.notify, "Queue cleared")
            self.call_from_thread(self._refresh_queue)
        except Exception as e:
            self.call_from_thread(self.notify, f"Clear queue failed: {e}", severity="error")

    def action_help(self) -> None:
        self.push_screen(HelpScreen())

    def on_unmount(self) -> None:
        """Clean up event subscriptions on exit."""
        if self._event_bridge:
            self._event_bridge.unsubscribe_all()
