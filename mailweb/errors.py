"""Domain errors. The web layer maps these to HTTP statuses (web/app.py)."""


class MailWebError(Exception):
    """Base class for errors whose message is safe to show to the user."""


class BadRequest(MailWebError):
    """The caller sent something invalid."""


class Unauthorized(MailWebError):
    """Login required or credentials wrong."""


class TooManyRequests(MailWebError):
    """Too many attempts; try again later."""


class NotFound(MailWebError):
    """A folder, message or attachment does not exist."""


class UpstreamError(MailWebError):
    """The IMAP server is unreachable or misbehaving."""


class LoginRejected(UpstreamError):
    """The IMAP server refused the user name or password; trying again would not help."""


class LoginBlocked(UpstreamError):
    """The IMAP server is refusing this address after too many failed logins."""


class Cancelled(MailWebError):
    """The work was cancelled on purpose (the user switched mailbox or cleared a search)."""
