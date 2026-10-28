"""Turkish letters and casing (B21, D21): I/i/İ/ı, Ş/ş, Ğ/ğ and the "NOTİON" trap."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from rota_shared import i18n, text

I18N_DIR = Path(i18n.__file__).parent / "i18n"


def test_turkish_upper_lower() -> None:
    assert text.upper("istanbul ılık", "tr") == "İSTANBUL ILIK"
    assert text.lower("İSTANBUL ILIK", "tr") == "istanbul ılık"
    assert text.upper("şeker ğ çiçek", "tr") == "ŞEKER Ğ ÇİÇEK"
    assert text.lower("ŞEKER Ğ ÇİÇEK", "tr") == "şeker ğ çiçek"
    assert text.upper("dilini", "en") == "DILINI"  # English UI must not get dotted capitals


def test_python_default_casing_is_wrong_for_turkish() -> None:
    """Documents why text.upper/lower exist: the builtins are locale-blind."""
    assert "istanbul".upper() == "ISTANBUL"  # wrong for Turkish
    assert len("İ".lower()) == 2  # i + combining dot


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Notion'a bağlan", "NOTION'A BAĞLAN"),
        ("Linear ile içe aktar", "LINEAR İLE İÇE AKTAR"),
        ("Write düğmesi", "WRITE DÜĞMESİ"),
        ("GitHub'dan çekildi", "GITHUB'DAN ÇEKİLDİ"),
    ],
)
def test_brand_names_keep_english_casing(source: str, expected: str) -> None:
    out = text.upper_ui(source, "tr")
    assert out == expected
    assert "NOTİON" not in out and "WRİTE" not in out and "LİNEAR" not in out


@pytest.mark.parametrize(
    "pair", [("ısı", "Isı", "ISI", "isi"), ("çağrı", "ÇAĞRI", "Çağrı"), ("İstanbul", "istanbul", "ISTANBUL")]
)
def test_search_key_matches_all_spellings(pair: tuple[str, ...]) -> None:
    assert len({text.search_key(p) for p in pair}) == 1


def test_i18n_catalogs_have_same_keys_and_real_turkish_letters() -> None:
    tr = json.loads((I18N_DIR / "tr.json").read_text(encoding="utf-8"))
    en = json.loads((I18N_DIR / "en.json").read_text(encoding="utf-8"))
    assert tr.keys() == en.keys()
    joined = "".join(tr.values())
    for ch in "İıŞşĞğÇçÖöÜü":
        assert ch in joined, f"missing {ch}: catalog may have been ASCII-folded"
    # ASCII-folded Turkish words that shipped before (Radar Z10 "Ucretsiz").
    for folded in ("Ucretsiz", "Gunduz", "Isler", "Bugun", "degistir", "gizli sayiliyor"):
        assert folded not in joined


def test_i18n_placeholders_and_fallback() -> None:
    assert i18n.t("brand.connect", "tr", brand="Notion") == "Notion hesabına bağlan"
    assert i18n.t("brand.connect", "en", brand="Notion") == "Connect to Notion"
    assert i18n.t("no.such.key", "tr") == "no.such.key"


def test_i18n_files_are_utf8_lf_without_bom() -> None:
    for f in I18N_DIR.glob("*.json"):
        raw = f.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf")
        assert b"\r\n" not in raw
        raw.decode("utf-8")
