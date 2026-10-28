from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator
from rota_shared import envelope

V = Draft202012Validator(envelope.ENVELOPE_SCHEMA)


def test_ok_and_fail_match_schema() -> None:
    V.validate(envelope.ok({"x": 1}, next_step={"tool": "next_action", "args": {}, "why": "go"}))
    V.validate(envelope.fail("NOT_FOUND", "No such item.", field="id", fix_hint="Use work_list.", retryable=True))


def test_unknown_error_code_is_a_bug() -> None:
    with pytest.raises(ValueError):
        envelope.fail("OOPS", "x")


def test_error_code_list_has_v2_codes() -> None:
    assert {
        "SCOPE_LOCKED",
        "TOOLSET_DISABLED",
        "RESPONSE_TRUNCATED",
        "RECHECK_REQUIRED",
        "AGENT_CANNOT_APPROVE",
    } <= envelope.ERROR_CODES


def test_extra_top_level_key_is_rejected() -> None:
    body = envelope.ok(None)
    body["veri"] = {}  # legacy Turkish key must not leak into v2
    assert not V.is_valid(body)


def test_response_units_are_the_budget_unit_and_lean_high() -> None:
    """BORC (envelope.py): one size count for the envelope and the MCP answer budget (no 4-chars guess, no copy)."""
    ascii_body = {"t": "a" * 300}
    turkish_body = {"t": "ı" * 300}  # dotless i: same length in letters, two bytes each
    assert envelope.response_units(ascii_body) == -(-len(json.dumps(ascii_body)) // 3)
    assert envelope.response_units(turkish_body) > envelope.response_units(ascii_body)
    assert envelope.response_units(turkish_body) > len(json.dumps(turkish_body, ensure_ascii=False)) // 4
    body = envelope.ok({"items": ["iş"] * 50})
    assert body["cost"]["response_tokens"] == envelope.response_units(
        {**body, "cost": {**body["cost"], "response_tokens": 0}}
    )
    assert envelope.RESPONSE_BUDGET < envelope.FULL_BUDGET
