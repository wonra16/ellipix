"""#121 labels and #122 re-measurement stamp."""

from __future__ import annotations

import pytest
from rota_shared import beyan


def test_remeasure_upgrades_only_a_matching_number_and_counts_the_rest() -> None:
    claims = [
        {"id": "a", "deger": 199, "etiket": "satici_beyani"},
        {"id": "b", "deger": 799, "etiket": "tahmin"},
        {"id": "c", "deger": "6-16 $", "etiket": "satici_beyani"},
    ]
    now = {"a": 199, "b": 899}
    out = beyan.remeasure(claims, lambda i: now[i], "2026-10-25")
    got = {c["id"]: (c["etiket"], c["olcum"]["sonuc"], c["olcum"]["simdi"]) for c in out["iddialar"]}
    assert got == {
        "a": ("kesin", "tamam", 199),
        "b": ("tahmin", "fark", 899),
        "c": ("satici_beyani", "bakilamadi", None),
    }
    assert out["damga"] == {"tarih": "2026-10-25", "tamam": 1, "fark": 1, "bakilamadi": 1}
    assert claims[0]["etiket"] == "satici_beyani"  # the input list is not changed
    assert beyan.stamp_text(out["damga"], "tr") == "Yeniden ölçüldü 2026-10-25: 1 tamam, 1 fark, 1 bakılamadı"
    assert "Re-measured on 2026-10-25" in beyan.stamp_text(out["damga"], "en")
    assert beyan.LABELS["satici_beyani"] == {"tr": "Satıcı beyanı", "en": "Seller's claim"}


def test_a_claim_without_a_known_label_is_refused() -> None:
    with pytest.raises(ValueError):
        beyan.remeasure([{"id": "x", "deger": 1, "etiket": "belki"}], lambda i: 1, "2026-10-25")
