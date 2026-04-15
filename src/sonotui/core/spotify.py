"""Spotify integration via SoCo's ShareLinkPlugin."""

from __future__ import annotations

import logging

import soco
from soco.plugins.sharelink import ShareLinkPlugin

log = logging.getLogger(__name__)


def add_spotify_to_queue(device: soco.SoCo, uri: str, as_next: bool = False) -> None:
    """Add a Spotify URI or share link to the speaker's queue.

    Accepts:
        - spotify:track:XXXX
        - spotify:album:XXXX
        - spotify:playlist:XXXX
        - https://open.spotify.com/track/XXXX
        - https://open.spotify.com/album/XXXX
        - etc.
    """
    share = ShareLinkPlugin(device)
    position = 1 if as_next else 0
    share.add_share_link_to_queue(uri, position=position)


def play_spotify_uri(device: soco.SoCo, uri: str) -> None:
    """Add a Spotify URI to the queue and start playing it immediately."""
    share = ShareLinkPlugin(device)
    queue_position = share.add_share_link_to_queue(uri)
    device.play_from_queue(queue_position)
