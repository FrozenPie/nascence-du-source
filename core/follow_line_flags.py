"""J-6276 (D-1568): env switch for follow_line.FOLLOW_LINE_STRICT_YES, so it can be turned on without a code edit.
Unset or anything but a clear "on" value gives False (the old behaviour, byte for byte)."""
import os

STRICT_YES_ENV = "NASCENCE_FOLLOW_LINE_STRICT_YES"
_ON = frozenset(("1", "true", "yes", "on"))


def strict_yes_from_env(environ=None) -> bool:
    """True only when NASCENCE_FOLLOW_LINE_STRICT_YES is 1/true/yes/on (case-insensitive)."""
    env = os.environ if environ is None else environ
    return str(env.get(STRICT_YES_ENV, "")).strip().lower() in _ON
