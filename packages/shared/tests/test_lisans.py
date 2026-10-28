"""The one signed lease (#415 G-06, #343): fixed algorithm, our keys only, bound to the account, short-lived.
VEKTOR is the fixed test vector a Rust port of ``dogrula`` (#320) must accept byte for byte."""

from __future__ import annotations

import base64
import json

import pytest
from rota_shared import lisans

pytest.importorskip("cryptography")

SEED = bytes(range(32))  # test-only key; never in ACIK_ANAHTARLAR outside tests
PUB = bytes.fromhex("03a107bff3ce10be1d70dd18e74bc09967e4d6309ba50d5f1ddc8664125531b8")
T0 = 1_800_000_000
VEKTOR = (
    "rl1.eyJjZXZyaW1kaXNpIjoxODAwNjkxMjAwLCJleHAiOjE4MDAwODY0MDAsImhha2xhciI6WyJzZW5hcnlvZGFuLWNla2ltZSJdLCJoZXNhcCI6"
    "ImhzcF90ZXN0IiwiaWF0IjoxODAwMDAwMDAwLCJraWQiOiJ0ZXN0IiwicGxhbiI6ImZvdW5kZXIiLCJ0dXIiOiJsaXNhbnMiLCJ2IjoxfQ"
    ".iaJ88Johlpq84u25mE0JzyiycUMMVE5E5dAyOPvAARYtxZi1PSYqQOl7j_lZDDciSOFNLu1FDknVUfMLQ7ORCQ"
)


@pytest.fixture(autouse=True)
def test_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lisans, "ACIK_ANAHTARLAR", {"test": PUB})


def test_vector_signs_and_verifies_the_same_bytes() -> None:
    y = lisans.lisans_yuku("hsp_test", "founder", ["senaryodan-cekime"], simdi=T0)
    assert lisans.imzala(y, SEED, "test") == VEKTOR
    got = lisans.dogrula(VEKTOR, "lisans", simdi=T0 + 60, hesap="hsp_test")
    assert got["haklar"] == ["senaryodan-cekime"] and got["plan"] == "founder"


def test_expiry_and_the_seven_offline_days() -> None:
    later = T0 + lisans.LISANS_SANIYE + 3600
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(VEKTOR, "lisans", simdi=later)
    assert e.value.kod == "sure"
    assert lisans.dogrula(VEKTOR, "lisans", simdi=later, cevrimdisi=True)["hesap"] == "hsp_test"
    with pytest.raises(lisans.LisansHata):
        lisans.dogrula(
            VEKTOR, "lisans", simdi=T0 + lisans.LISANS_SANIYE + lisans.CEVRIMDISI_SANIYE + 1, cevrimdisi=True
        )


def _parts(tok: str) -> tuple[dict[str, object], str]:
    _, body, sig = tok.split(".")
    return json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))), sig


def _enc(d: dict[str, object]) -> str:
    raw = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


@pytest.mark.parametrize(
    "bad",
    ["", "rl1.x", "rl2" + VEKTOR[3:], VEKTOR[:-4] + "AAAA"],
)
def test_broken_tokens_never_verify(bad: str) -> None:
    with pytest.raises(lisans.LisansHata):
        lisans.dogrula(bad, "lisans", simdi=T0)


def test_edited_rights_fail_the_signature_and_alg_none_is_not_a_door() -> None:
    y, sig = _parts(VEKTOR)
    y["haklar"] = ["senaryodan-cekime", "video-kurgu"]
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(f"rl1.{_enc(y)}.{sig}", "lisans", simdi=T0)
    assert e.value.kod == "imza"
    y2, _ = _parts(VEKTOR)
    y2["alg"] = "none"  # a header the token chooses is not read at all
    with pytest.raises(lisans.LisansHata):
        lisans.dogrula(f"rl1.{_enc(y2)}.", "lisans", simdi=T0)


def test_unknown_key_wrong_kind_and_other_account() -> None:
    other = lisans.imzala(lisans.lisans_yuku("hsp_test", "founder", [], simdi=T0), bytes(32), "test")
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(other, "lisans", simdi=T0)  # signed by a key that is not ours under our kid
    assert e.value.kod == "imza"
    stranger = lisans.imzala(lisans.lisans_yuku("hsp_test", "founder", [], simdi=T0), SEED, "yabanci")
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(stranger, "lisans", simdi=T0)
    assert e.value.kod == "anahtar"
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(VEKTOR, "adim", simdi=T0)
    assert e.value.kod == "tur"
    with pytest.raises(lisans.LisansHata) as e:
        lisans.dogrula(VEKTOR, "lisans", simdi=T0, hesap="hsp_baska")
    assert e.value.kod == "hesap"


def test_no_production_key_means_nothing_opens(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lisans, "ACIK_ANAHTARLAR", {})
    with pytest.raises(lisans.LisansHata):
        lisans.dogrula(VEKTOR, "lisans", simdi=T0)


def test_step_lease_is_short() -> None:
    tok = lisans.imzala(lisans.adim_yuku("hsp_test", "senaryodan-cekime", 2, "ab" * 32, simdi=T0), SEED, "test")
    assert lisans.dogrula(tok, "adim", simdi=T0 + 60, hesap="hsp_test")["adim"] == 2
    with pytest.raises(lisans.LisansHata):
        lisans.dogrula(tok, "adim", simdi=T0 + lisans.ADIM_SANIYE + 1)
