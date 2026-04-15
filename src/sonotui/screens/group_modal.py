"""Group target picker modal."""

from __future__ import annotations

from typing import Dict

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Label, ListItem, ListView

from sonotui.core.speaker import SpeakerState


class GroupTargetSelected(Message):
    """Posted when a group target is selected."""

    def __init__(self, source_uid: str, target_uid: str) -> None:
        self.source_uid = source_uid
        self.target_uid = target_uid
        super().__init__()


class GroupModal(ModalScreen):
    """Modal for selecting which speaker to group with."""

    BINDINGS = [
        Binding("escape", "dismiss", "Cancel"),
    ]

    DEFAULT_CSS = """
    GroupModal {
        align: center middle;
    }

    #group-dialog {
        width: 40;
        height: auto;
        max-height: 70%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }
    """

    def __init__(
        self,
        source_uid: str,
        speakers: Dict[str, SpeakerState],
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._source_uid = source_uid
        self._speakers = speakers

    def compose(self) -> ComposeResult:
        source_name = self._speakers.get(self._source_uid, SpeakerState(uid="", name="?", ip="")).name
        with Vertical(id="group-dialog"):
            yield Label(f"Group '{source_name}' with:")
            yield Label("")
            items = []
            for uid, state in sorted(self._speakers.items(), key=lambda x: x[1].name):
                if uid == self._source_uid or not state.online:
                    continue
                coord_tag = " (coordinator)" if state.is_coordinator else ""
                items.append(ListItem(Label(f"  {state.name}{coord_tag}"), id=f"gt-{uid}"))
            if items:
                yield ListView(*items, id="group-target-list")
            else:
                yield Label("  No other speakers available", classes="muted")

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        item_id = event.item.id or ""
        if item_id.startswith("gt-"):
            target_uid = item_id[3:]
            self.dismiss(GroupTargetSelected(self._source_uid, target_uid))
