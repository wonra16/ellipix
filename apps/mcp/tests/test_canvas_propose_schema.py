"""canvas_propose's schema says what the desk accepts (apps/desk/pano_core/kart.py CANVAS_OPS, _options): rename and
2-3 options, each with title, plus, minus, better and its own ops."""

from __future__ import annotations

from rota_mcp.server import _invalid

RENAME = {"op": "rename", "id": "k_1", "title": "Clearer title"}


def test_rename_and_options_pass_unknown_ops_do_not() -> None:
    assert _invalid("canvas_propose", {"ops": [RENAME], "reason": "a clearer title"}) is None
    two = [
        {"title": "Fast", "plus": "a day", "minus": "rough", "better": "add a check", "ops": [RENAME]},
        {"title": "Careful", "ops": [{"op": "add", "title": "Review", "stage": "1"}]},
    ]
    assert (
        _invalid("canvas_propose", {"options": two, "reason": "two real ways"}) is None
    )  # options alone: the desk takes the first one's ops
    assert (
        _invalid("canvas_propose", {"ops": [{"op": "delete", "id": "k_1"}], "reason": "testing the schema"}) is not None
    )
    assert (
        _invalid("canvas_propose", {"options": two[:1], "reason": "testing the schema"}) is not None
    )  # 2-3 alternatives, never one
