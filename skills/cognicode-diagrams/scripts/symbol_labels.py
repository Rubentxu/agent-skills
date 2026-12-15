"""Short visible labels for long CogniCode symbol ids (CGH-282).

One derivation shared by the editorial projection, the C4 derived view
and the navigable atlas: the last path tail plus the symbol name, read
from the recorded query location when one exists, else from the id's
own segments. The forms CogniCode emits are ``path:name:line`` and
``name@path:line``; anything else needs a recorded location. Nothing is
guessed beyond the id's own segments and the recorded positions, and
``None`` means "no honest derivation": callers keep the full id.
"""
from __future__ import annotations


def short_symbol_label(symbol: str, path: str | None = None, tail: int = 3) -> str | None:
    """``tail/path · name`` for a long symbol id, or ``None`` if underivable."""
    segs = symbol.rsplit(":", 2)
    digit_last = bool(segs) and segs[-1].lstrip("-").isdigit()
    if len(segs) == 3 and digit_last:
        name, origin = segs[-2], path or segs[0]
    elif len(segs) == 2 and digit_last and "@" in segs[0]:
        name, at_origin = segs[0].split("@", 1)
        origin = path or at_origin
    elif path:
        name, origin = segs[-1].split("@", 1)[0], path
    else:
        return None
    parts = [p for p in str(origin).split("/") if p]
    shown = "/".join(parts[-tail:]) if parts else ""
    derived = f"{shown} · {name}" if shown else name
    return derived or None
