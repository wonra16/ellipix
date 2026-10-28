"""Writing checker and delivery contract (RADAR-UCTAN-UCA §2, §1.4, §9.6, §9.9, §9.13)."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest
from rota_shared import delivery, writing

ROOT = Path(__file__).resolve().parents[3]


def _rules(text: str, **kw: Any) -> list[str]:
    return [f["rule"] for f in writing.check(text, **kw)["findings"]]


@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("Bu araç sektörde önemli bir rol oynamaktadır.", "banned"),
        ("Günümüzde herkes video çekiyor.", "banned"),
        ("Bu bağlamda bir adım daha atıldı.", "banned"),
        ("Sonuç olarak iki seçenek kaldı.", "filler"),
        ("Unutmamak gerekir ki fiyat değişebilir.", "filler"),
        ("Harika soru! Cevap şu.", "chat"),
        ("Uzmanlara göre bu yıl büyüyecek.", "authority"),
        ("Let's delve into the details.", "banned"),
        ("In today's fast-paced world, speed wins.", "banned"),
        ("It's important to note that prices vary.", "filler"),
        ("This tool is a real game-changer.", "banned"),
        ("Great question! Here is the answer.", "chat"),
        ("Experts say it will grow.", "authority"),
    ],
)
def test_phrase_hits_tr_and_en(text: str, rule: str) -> None:
    report = writing.check(text)
    assert rule in _rules(text) and report["passed"] is False
    f = next(f for f in report["findings"] if f["rule"] == rule)
    assert text[f["span"][0] : f["span"][1]] == f["text"] and f["suggestion"]


def test_turkish_casefold_dotted_and_dotless_i() -> None:
    """İ/ı must fold: an all-caps heading and a dotless spelling are still caught, spans stay on the original."""
    text = "GÜNÜMÜZDE İŞLER. ÇIĞIR AÇAN BIR ARAÇ. Önemli Bİr Rol Oynar."
    found = writing.check(text)["findings"]
    assert [f["text"] for f in found if f["rule"] == "banned"] == ["GÜNÜMÜZDE", "ÇIĞIR AÇAN", "Önemli Bİr Rol Oynar"]


def test_authority_with_a_link_is_not_borrowed() -> None:
    assert "authority" not in _rules("Uzmanlara göre büyüyor: https://example.org/rapor")


def test_structural_checks() -> None:
    long = "Bu " + " ".join(["kelime"] * 31) + "."
    assert "long_sentence" in _rules(long)
    same = "Radar buldu. Radar okudu. Radar yazdı."
    assert "same_start" in _rules(same)
    triads = "Hızlı, kolay ve güvenli. Ucuz, sade ve net. Yeni, taze ve canlı."
    assert _rules(triads).count("triad_overuse") == 3
    assert "triad_overuse" not in _rules("Hızlı, kolay ve güvenli bir araç.")  # one triad is fine


def test_code_is_not_prose() -> None:
    assert writing.check("Komut: `delve --günümüzde` çalışıyor.")["passed"]


def test_claim_without_source_only_in_delivery_mode() -> None:
    text = "## Bulgular\nYeni model 8 GB kartta çalışıyor https://example.org/model\nFiyatı geçen hafta yarıya indi.\n"
    found = writing.check(text, delivery=True)["findings"]
    assert [f["text"] for f in found] == ["Fiyatı geçen hafta yarıya indi."]
    assert writing.check(text)["passed"]


def test_clean_sample_passes() -> None:
    tr = "Yeni video modeli 8 GB kartta çalışıyor. Lisansı ticari kullanıma açık. Bu hafta denemeye değer."
    en = "The new model runs on an 8 GB card. Its license allows commercial use. Worth a test this week."
    assert writing.check(tr)["passed"] and writing.check(en, lang="en")["passed"]


def test_skill_rule_list_is_the_checker_list() -> None:
    refs = ROOT / "packages/deneyim/skills/yazi-denetcisi/references"
    assert json.loads((refs / "rules.json").read_text(encoding="utf-8")) == writing.RULES
    assert json.loads((refs / "delivery.schema.json").read_text(encoding="utf-8")) == delivery.SCHEMA


# ---- delivery contract ---------------------------------------------------------------------------------------

FULL_ITEM = {
    "bulgu": "Yeni model 8 GB kartta çalışıyor.",
    "sana_ne_demek": "Kendi bilgisayarında üretebilirsin.",
    "sonraki_adim": "10 dakikalık deneme kur.",
    "guven": {"not": "B", "bagimsiz_kaynak": 2},
    "neden": "Yerel üretim hedefin var.",
    "yenilik": "Önceki sürüm 24 GB istiyordu.",
    "as_of": "2026-10-25",
    "kaynaklar": [{"url": "https://example.org/model", "tarih": "2026-10-24"}],
}


def _delivery(depth: str, item: dict[str, Any], durum: str = "hazir", eylemli: bool = True) -> dict[str, Any]:
    contract = {"uzunluk": 150, "derinlik": depth, "bicim": "liste", "okur": "yönetmen", "karar": "Dene."}
    return {"sozlesme": contract, "durum": durum, "eylemli": eylemli, "maddeler": [item]}


def _both(d: Any) -> list[str]:
    """The hand walker and the jsonschema library must agree on every sample."""
    jsonschema = pytest.importorskip("jsonschema")
    problems = delivery.validate(d)
    assert bool(problems) == (not jsonschema.Draft202012Validator(delivery.SCHEMA).is_valid(d)), problems
    return problems


def test_schema_is_valid_json_schema() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    jsonschema.Draft202012Validator.check_schema(delivery.SCHEMA)


def test_cabuk_needs_only_bulgu_and_guven_derin_needs_the_full_item() -> None:
    short = {"bulgu": FULL_ITEM["bulgu"], "guven": FULL_ITEM["guven"]}
    assert _both(_delivery("cabuk", short)) == []
    problems = _both(_delivery("derin", short))
    assert "$.maddeler[0].kaynaklar: required" in problems and "$.maddeler[0].sonraki_adim: required" in problems
    assert _both(_delivery("derin", FULL_ITEM)) == []


def test_next_step_only_for_actionable_intents() -> None:
    item = {k: v for k, v in FULL_ITEM.items() if k != "sonraki_adim"}
    assert _both(_delivery("standart", item, eylemli=False)) == []
    assert _both(_delivery("standart", item, eylemli=True)) == ["$.maddeler[0].sonraki_adim: required"]


def test_erisilemedi_requires_tried_paths() -> None:
    d = _delivery("cabuk", FULL_ITEM, durum="erisilemedi") | {"maddeler": []}
    assert _both(d) == ["$.tried_paths: required"]
    assert _both(d | {"tried_paths": []}) == ["$.tried_paths: needs at least 1"]
    assert _both(d | {"tried_paths": ["public page: 403", "own browser session: login wall"]}) == []
    assert _both(_delivery("cabuk", FULL_ITEM, durum="yok") | {"maddeler": []}) == []
    assert _both(_delivery("cabuk", FULL_ITEM) | {"maddeler": []}) == ["$.maddeler: needs at least 1"]


def test_bad_values_are_named() -> None:
    d = _delivery("cok-derin", copy.deepcopy(FULL_ITEM))
    d["maddeler"][0]["guven"]["not"] = "E"
    d["maddeler"][0]["kaynaklar"][0]["url"] = "ftp://x"
    problems = _both(d)
    assert any(p.startswith("$.sozlesme.derinlik") for p in problems)
    assert any(p.startswith("$.maddeler[0].guven.not") for p in problems)
    assert any(p.startswith("$.maddeler[0].kaynaklar[0].url") for p in problems)
