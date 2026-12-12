"""Answers one question from FETCH BODYSTRUCTURE: does a message have attachments?

The rules match mail/body.py, so the paperclip in the list agrees with what the reader shows.
"""
from __future__ import annotations

import re
from typing import Iterable

_TOKEN = re.compile(rb'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')
_LITERAL_MARK = re.compile(rb"\{\d+\}\s*$")


def _tokens(data: Iterable):
    """imaplib splits a response at every literal: (text ending in {n}, literal), more text..."""
    for item in data:
        text, literal = item if isinstance(item, tuple) else (item, None)
        if not isinstance(text, bytes):
            continue
        if literal is not None:
            text = _LITERAL_MARK.sub(b"", text)
        for token in _TOKEN.findall(text):
            if token in (b"(", b")"):
                yield token
            elif token.startswith(b'"'):
                yield re.sub(rb"\\(.)", rb"\1", token[1:-1]).decode("utf-8", "replace")
            else:
                yield None if token.upper() == b"NIL" else token.decode("utf-8", "replace")
        if literal is not None:
            yield literal.decode("utf-8", "replace")


def _lists(data: Iterable):
    """The top-level parenthesised lists, one per message."""
    stack: list = []
    for token in _tokens(data):
        if token == b"(":
            stack.append([])
        elif token == b")":
            if stack:
                done = stack.pop()
                if stack:
                    stack[-1].append(done)
                else:
                    yield done
        elif stack:
            stack[-1].append(token)


def has_attachments(part: list) -> bool:
    if isinstance(part[0], list):                                  # multipart: its parts come first
        for child in part:
            if not isinstance(child, list):
                return False
            if has_attachments(child):
                return True
        return False
    main, sub = part[0].lower(), part[1].lower()
    if (main, sub) == ("message", "rfc822"):
        return True
    at = 9 if main == "text" else 8                                # text parts have an extra "lines" field
    disposition = part[at] if len(part) > at and isinstance(part[at], list) else None
    if disposition and (disposition[0] or "").lower() == "attachment":
        return True
    params = list(part[2] or [])
    if disposition and len(disposition) > 1:
        params += disposition[1] or []
    named = any((key or "").lower().startswith(("name", "filename")) for key in params[::2])
    if main == "text" and sub in ("plain", "html") and not named:
        return False
    return not (main == "image" and part[3])                       # an inline image has a Content-ID


def parse_attachment_flags(data: Iterable) -> dict[int, bool]:
    """FETCH (UID BODYSTRUCTURE) data -> {uid: has attachments}. Unreadable entries are left out."""
    flags = {}
    for message in _lists(data):
        try:
            items = {message[i].upper(): message[i + 1] for i in range(0, len(message) - 1, 2)}
            flags[int(items["UID"])] = has_attachments(items["BODYSTRUCTURE"])
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            continue
    return flags
