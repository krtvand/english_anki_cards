"""The error types the CLI turns into {"error": message} with no traceback."""


class CommandError(Exception):
    """A command refused or failed for a reason the user can act on; the message says why."""


class DictionaryError(CommandError):
    """Cambridge couldn't be reached, answered with an unexpected status, or served a page
    whose layout isn't recognised."""
