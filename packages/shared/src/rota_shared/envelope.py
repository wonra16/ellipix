"""Response envelope v2: {ok, data, warnings, cost, next_step} (+ error on failure).

Source: MCP-MIMARISI-v2 sec. 2.2-2.3. Every MCP tool and every REST endpoint answers in this shape.
"""

from __future__ import annotations

import json
from typing import Any

# MCP-MIMARISI-v2 sec. 2.3: v1 codes + 4 new ones. Order is not significant.
ERROR_CODES: frozenset[str] = frozenset(
    {
        "INVALID_INPUT",
        "MISSING_FIELD",
        "NOT_FOUND",
        "SCOPE_DENIED",
        "AGENT_CANNOT_APPROVE",
        "TRUST_TOO_LOW",
        "CAPABILITY_TOO_LOW",
        "PLAN_LIMIT",
        "LEASE_LOST",
        "VERSION_CONFLICT",
        "BUDGET_CAP",
        "RATE_LIMITED",
        "UNTRUSTED_ORIGIN",
        "PRIVACY_LOCAL_ONLY",
        "STEP_FAILED",
        "ATTEMPTS_EXHAUSTED",
        "LOOP_DETECTED",
        "PENDING",
        "INTERNAL",
        "SCOPE_LOCKED",
        "TOOLSET_DISABLED",
        "RESPONSE_TRUNCATED",
        "RECHECK_REQUIRED",
    }
)

JUDGES = ("none", "server_small", "second_agent", "human")

ENVELOPE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["ok", "data", "warnings", "cost", "next_step"],
    "properties": {
        "ok": {"type": "boolean"},
        "data": {"type": ["object", "null"]},
        "warnings": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["code", "message"],
                "properties": {"code": {"type": "string"}, "message": {"type": "string"}},
            },
        },
        "cost": {
            "type": "object",
            "additionalProperties": False,
            "required": ["credits", "response_tokens"],
            "properties": {
                "credits": {"type": "integer", "minimum": 0},
                "response_tokens": {"type": "integer", "minimum": 0},
                "client_tokens_est": {"type": "integer", "minimum": 0},
                "judge": {"enum": list(JUDGES)},
            },
        },
        "next_step": {
            "type": ["object", "null"],
            "additionalProperties": False,
            "required": ["tool", "args", "why"],
            "properties": {
                "tool": {"type": "string"},
                "args": {"type": "object"},
                "why": {"type": "string", "maxLength": 200},
                "missing_fields": {"type": "array", "items": {"type": "string"}},
            },
        },
        "error": {
            "type": "object",
            "additionalProperties": False,
            "required": ["code", "message", "retryable"],
            "properties": {
                "code": {"enum": sorted(ERROR_CODES)},
                "field": {"type": "string"},
                "message": {"type": "string"},
                "fix_hint": {"type": "string"},
                "example": {"type": "object"},
                "retryable": {"type": "boolean"},
            },
        },
    },
}


RESPONSE_BUDGET = 1500  # the answer budget (MCP v2 2.8), in response units; the MCP edge shortens above it
FULL_BUDGET = 6000  # the same with detail=full


def response_units(body: dict[str, Any]) -> int:
    """An answer's size in the budget's unit (reported as ``cost.response_tokens``): one unit per 3 UTF-8 bytes of
    its JSON, rounded up. Each client model counts its own tokens differently, so the budget is defined without
    one model's tokenizer and leans high: Turkish letters are 2 bytes, so Turkish weighs more than ASCII."""
    return max(1, -(-len(json.dumps(body, ensure_ascii=False).encode("utf-8")) // 3))


def ok(
    data: dict[str, Any] | None,
    *,
    warnings: list[dict[str, str]] | None = None,
    next_step: dict[str, Any] | None = None,
    credits: int = 0,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "ok": True,
        "data": data,
        "warnings": warnings or [],
        "cost": {"credits": credits, "response_tokens": 0, "judge": "none"},
        "next_step": next_step,
    }
    body["cost"]["response_tokens"] = response_units(body)
    return body


def fail(
    code: str,
    message: str,
    *,
    field: str | None = None,
    fix_hint: str | None = None,
    retryable: bool = False,
    next_step: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if code not in ERROR_CODES:
        raise ValueError(f"unknown error code: {code}")
    error: dict[str, Any] = {"code": code, "message": message, "retryable": retryable}
    if field:
        error["field"] = field
    if fix_hint:
        error["fix_hint"] = fix_hint
    body: dict[str, Any] = {
        "ok": False,
        "data": None,
        "warnings": [],
        "cost": {"credits": 0, "response_tokens": 0},
        "next_step": next_step,
        "error": error,
    }
    body["cost"]["response_tokens"] = response_units(body)
    return body
