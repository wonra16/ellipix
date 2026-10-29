"""English HTTP routes (Tur 24). The desk's routes were named in Turkish; every one now also answers under its English
name (docs/GLOSSARY.md). The handlers keep the old names inside, so both names reach the same code, the same gates
and the same checks, and every installed agent, launcher and deep link that uses an old name keeps working.

``route_aliases.json`` maps each English route, and each English prefix of one, to the old route. ``internal()`` turns
a request path into the name the handlers use; an old path, or one that is not a desk route, comes back unchanged.
The desk server applies it to every request (server.py Handler.parse_request), the cloud does the same before its own
routing (rota_api main), and ``english()`` gives the English name for a client or a document.

``route_renames.json`` is the other way round, for routes whose handler already carries the English name (added after
Tur 24): each old name maps to the English one, so a caller that still uses the old name reaches the same handler.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

PREFIX = "/api/v2/"


@lru_cache(maxsize=1)
def aliases() -> dict[str, str]:
    """English route (or prefix) -> old route."""
    return json.loads((Path(__file__).with_name("route_aliases.json")).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def renamed() -> dict[str, str]:
    """Old route -> English route, for handlers that carry the English name."""
    return json.loads((Path(__file__).with_name("route_renames.json")).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _old_to_english() -> dict[str, str]:
    return {old: new for new, old in aliases().items()}


def _longest(path: str, table: dict[str, str]) -> str:
    """The table's value for the longest key that is the path itself or a whole-segment prefix of it."""
    if path in table:
        return table[path]
    cut = path
    while (i := cut.rfind("/")) > len(PREFIX) - 1:
        cut = cut[:i]
        if cut in table:
            return table[cut] + path[len(cut) :]
    return path


def internal(path: str) -> str:
    """The route name the handlers use: an English route becomes its old name; anything else is returned as it is.
    ``path`` may carry a query string (it is kept)."""
    if not path.startswith(PREFIX):
        return path
    route, sep, query = path.partition("?")
    if route not in renamed().values():
        route = _longest(route, aliases())
        route = renamed().get(route, route)
    return route + sep + query


def english(path: str) -> str:
    """The English name of an old route (or of a path under an old prefix); other paths come back unchanged."""
    if not path.startswith(PREFIX):
        return path
    route, sep, query = path.partition("?")
    return (renamed().get(route) or _longest(route, _old_to_english())) + sep + query
