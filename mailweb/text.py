"""Small text checks shared by several layers."""


def has_control_chars(value: str) -> bool:
    """True for CR, LF, NUL and friends, which must never reach a line-based protocol."""
    return any(ord(c) < 32 or ord(c) == 127 for c in value)
