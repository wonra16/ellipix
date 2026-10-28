"""Product text for the account edge (TR + EN in messages.json; source code stays ASCII)."""

from __future__ import annotations

import json
import os
from typing import Any

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "messages.json"), encoding="utf-8") as _f:
    MESSAGES: dict[str, dict[str, str]] = json.load(_f)


def t(key: str, lang: str = "tr", **kw: Any) -> str:
    s = MESSAGES.get(lang, {}).get(key) or MESSAGES["tr"].get(key) or key
    return s.format(**kw) if kw else s


class Fail(ValueError):
    """An error the person reads: a message key plus its values, turned into text at the HTTP edge."""

    def __init__(self, key: str, **kw: Any) -> None:
        super().__init__(t(key, **kw))
        self.key, self.kw = key, kw

    def text(self, lang: str) -> str:
        return t(self.key, lang, **self.kw)
