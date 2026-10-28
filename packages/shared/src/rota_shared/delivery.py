"""Radar delivery contract and item schema (RADAR-UCTAN-UCA 1.4, 9.6, 9.9): validate(delivery) -> problems.

rota-shared has no dependencies, so this walks the subset of JSON Schema that schemas/delivery.schema.json uses
(the schema stays the single source; tests check the same samples against the jsonschema library).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SCHEMA: dict[str, Any] = json.loads(
    (Path(__file__).parent / "schemas" / "delivery.schema.json").read_text(encoding="utf-8")
)
STATUSES = tuple(SCHEMA["properties"]["durum"]["enum"])
_TYPES: dict[str, Any] = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int}


_EN = {
    "type": "{path}: expected {t}",
    "enum": "{path}: must be one of {v}",
    "const": "{path}: must be {v!r}",
    "empty": "{path}: empty",
    "pattern": "{path}: does not match {v}",
    "minimum": "{path}: below {v}",
    "minItems": "{path}: needs at least {v}",
    "required": "{path}: required",
    "extra": "{path}: not allowed",
}


def english(code: str, path: str, **kw: Any) -> str:
    return _EN[code].format(path=path, **kw)


def walk(
    value: Any,
    schema: dict[str, Any],
    path: str,
    out: list[str],
    root: dict[str, Any] | None = None,
    say: Any = english,
) -> None:
    """Every problem of ``value`` against ``schema`` (``root`` holds the $defs), each worded by ``say(code, path)``."""
    root = SCHEMA if root is None else root
    if "$ref" in schema:  # shortcut: local "#/$defs/x" refs only, the one form our schema uses
        schema = root["$defs"][schema["$ref"].rsplit("/", 1)[1]]
    t = schema.get("type")
    if t and (not isinstance(value, _TYPES[t]) or (t == "integer" and isinstance(value, bool))):
        out.append(say("type", path, t=t))
        return
    if "enum" in schema and value not in schema["enum"]:
        out.append(say("enum", path, v=schema["enum"]))
    if "const" in schema and value != schema["const"]:
        out.append(say("const", path, v=schema["const"]))
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            out.append(say("empty", path))
        if "pattern" in schema and not re.search(schema["pattern"], value):
            out.append(say("pattern", path, v=schema["pattern"]))
    if isinstance(value, int) and "minimum" in schema and value < schema["minimum"]:
        out.append(say("minimum", path, v=schema["minimum"]))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            out.append(say("minItems", path, v=schema["minItems"]))
        for i, v in enumerate(value):
            if "items" in schema:
                walk(v, schema["items"], f"{path}[{i}]", out, root, say)
    if isinstance(value, dict):
        out.extend(say("required", f"{path}.{k}") for k in schema.get("required", ()) if k not in value)
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties")
        if extra is False:
            out.extend(say("extra", f"{path}.{k}") for k in value if k not in props)
        elif isinstance(extra, dict):  # a map keyed by id (the bible): every value has the same shape
            for k in value:
                if k not in props:
                    walk(value[k], extra, f"{path}.{k}", out, root, say)
        for k, sub in props.items():
            if k in value:
                walk(value[k], sub, f"{path}.{k}", out, root, say)
    for sub in schema.get("allOf", ()):
        walk(value, sub, path, out, root, say)
    if "if" in schema:
        probe: list[str] = []
        walk(value, schema["if"], path, probe, root, say)
        if not probe:
            walk(value, schema["then"], path, out, root, say)


def validate(delivery: Any) -> list[str]:
    """Every problem with one delivery, as 'path: reason'; empty means valid."""
    out: list[str] = []
    walk(delivery, SCHEMA, "$", out)
    return out
