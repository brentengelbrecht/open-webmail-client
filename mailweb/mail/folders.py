"""Folder presentation rules (ordering). Add special-folder handling here."""
from __future__ import annotations

from .models import Folder

_PRIORITY = ["inbox", "starred", "important", "sent", "sent mail", "drafts", "all mail", "spam", "trash"]


# The name in _PRIORITY whose position each server-given role takes, whatever the folder is called.
_ROLE_AS = {"flagged": "starred", "important": "important", "sent": "sent", "drafts": "drafts",
            "all": "all mail", "archive": "all mail", "junk": "spam", "trash": "trash"}


def _key(folder: Folder):
    lowered = folder.name.lower()
    known = _ROLE_AS.get(folder.role, lowered)
    rank = _PRIORITY.index(known) if known in _PRIORITY else len(_PRIORITY)
    return rank, lowered


def order_folders(folders: list[Folder]) -> list[Folder]:
    return sorted(folders, key=_key)
