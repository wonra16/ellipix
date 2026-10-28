"""d6 delivery rules: what never leaves (leak check), immutable versions, the pack zip, access and feedback."""

from __future__ import annotations

import io
import json
import os
import zipfile
from pathlib import Path

import pytest
from rota_shared import teslim as kural

ANAHTAR = "sk-ant-" + "a" * 30
TC = "10000000146"  # a checksum-valid made-up TR id


@pytest.mark.parametrize(
    ("ad", "neden"),
    [
        ("cikti/film.mp4", ""),
        ("cikti/afis.png", ""),
        ("teslim/rapor.pdf", ""),
        ("site/index.html", ""),
        ("_ara/taslak.mp4", "calisma_alani"),
        (".git/config", "calisma_alani"),
        ("notlar/sohbet-gunlugu.md", "gizli_dosya"),
        ("chat-transcript.txt", "gizli_dosya"),
        ("ayarlar.json", "gizli_dosya"),
        ("deploy/.env", "calisma_alani"),
        ("keys/server.pem", "gizli_dosya"),
        ("PERSON.md", "gizli_dosya"),
        ("node_modules/x/a.png", "gizli_dosya"),
        ("cikti/proje.psd", "tur"),
    ],
)
def test_names_that_never_leave(ad: str, neden: str) -> None:
    assert kural.ad_neden(ad) == neden


def test_paths_outside_the_project_are_refused() -> None:
    for kotu in ("../x.png", "a/../../x.png", "C:/x.png", "", "a//b.png"):
        with pytest.raises(kural.TeslimHata):
            kural.guvenli_yol(kotu)


def test_personal_data_is_masked_and_a_key_refuses_the_file() -> None:
    durum, temiz, notlar = kural.icerik_denetle("not.md", f"Yaz: ali@ornek.com, 0532 123 45 67, TC {TC}.".encode())
    assert durum == "maskeli" and b"ali@ornek.com" not in temiz and TC.encode() not in temiz and b"0532" not in temiz
    assert {"email", "phone", "tc_kimlik"} <= set(notlar)
    assert kural.icerik_denetle("not.md", f"key={ANAHTAR}".encode())[0] == "sir"
    assert kural.icerik_denetle("film.mp4", f"key={ANAHTAR}".encode()) == ("uygun", f"key={ANAHTAR}".encode(), [])
    assert kural.icerik_denetle("a.txt", b"siparis 4111 1111 1111 1112")[0] == "uygun"  # not Luhn-valid: no mask
    with pytest.raises(kural.TeslimHata):
        kural.metin_temizle(f"hello {ANAHTAR}")


def test_versions_are_written_once_and_sealed(tmp_path: Path) -> None:
    d = kural.Depo(str(tmp_path))
    d.kaydet("tsl-abc123", {"id": "tsl-abc123", "surumler": []})
    m1 = d.surum_yaz("tsl-abc123", 1, [("cikti/a.png", b"one")], "ilk", None, "kisi")
    d.kaydet("tsl-abc123", {"id": "tsl-abc123", "surumler": [kural.surum_ozeti(m1)]})
    with pytest.raises(kural.TeslimHata) as e:
        d.surum_yaz("tsl-abc123", 1, [("cikti/a.png", b"changed")], "", None, "kisi")
    assert e.value.kod == "SURUM_VAR"
    m2 = d.surum_yaz("tsl-abc123", 2, [("cikti/a.png", b"two")], "ikinci", None, "kisi")
    d.kaydet("tsl-abc123", {"id": "tsl-abc123", "surumler": [kural.surum_ozeti(m1), kural.surum_ozeti(m2)]})
    assert d.surum("tsl-abc123")["n"] == 2 and d.surum("tsl-abc123", 1)["aciklama"] == "ilk"
    assert Path(d.dosya("tsl-abc123", 1, "cikti/a.png")).read_bytes() == b"one"  # the old version is untouched
    with pytest.raises(kural.TeslimHata):
        d.dosya("tsl-abc123", 1, "cikti/b.png")  # only files of the manifest are served
    yol = tmp_path / "tsl-abc123" / "v1" / "manifest.json"
    m = json.loads(yol.read_text(encoding="utf-8"))
    m["aciklama"] = "rewritten"
    yol.write_text(json.dumps(m), encoding="utf-8")
    with pytest.raises(kural.TeslimHata) as e:
        d.surum("tsl-abc123", 1)
    assert e.value.kod == "MUHUR"


def _zip(tmp_path: Path, dosyalar: list[tuple[str, bytes]]) -> bytes:
    d = kural.Depo(str(tmp_path / "masa"))
    m = d.surum_yaz("tsl-zip001", 1, dosyalar, "aciklama", None, "kisi")
    d.kaydet("tsl-zip001", {"id": "tsl-zip001", "surumler": [kural.surum_ozeti(m)]})
    return kural.zip_yap(d, "tsl-zip001", 1, {"baslik": "Film", "proje": "p-x"})


def _yeniden(veri: bytes, fn: object) -> bytes:
    src = zipfile.ZipFile(io.BytesIO(veri))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for i in src.infolist():
            z.writestr(i.filename, fn(i.filename, src.read(i.filename)))  # type: ignore[operator]
    return out.getvalue()


def test_the_pack_zip_is_checked_again_on_the_other_side(tmp_path: Path) -> None:
    veri = _zip(tmp_path, [("cikti/a.png", b"png"), ("cikti/not.md", b"ok")])
    bilgi, dosyalar = kural.zip_ac(veri)
    assert bilgi["kaynak"] == "tsl-zip001" and [a for a, _ in dosyalar] == ["cikti/a.png", "cikti/not.md"]
    # a file swapped after sealing
    with pytest.raises(kural.TeslimHata) as e:
        kural.zip_ac(_yeniden(veri, lambda ad, b: b"other" if ad.endswith("a.png") else b))
    assert e.value.kod == "MUHUR"

    # a manifest edited to carry a key file and resealed by hand is still refused by name and by content
    def kotu(ad: str, b: bytes, yeni: str, icerik: bytes) -> bytes:
        if ad != "paket.json":
            return icerik if ad.endswith("not.md") else b
        p = json.loads(b)
        for f in p["manifest"]["dosyalar"]:
            if f["ad"].endswith("not.md"):
                f["ad"], f["sha256"] = yeni, kural._sha(icerik)
        p["manifest"]["muhur"] = kural.muhur(p["manifest"])
        return json.dumps(p).encode()

    sirli = _yeniden(veri, lambda ad, b: kotu(ad, b, "cikti/not.md", f"x {ANAHTAR}".encode()))
    with pytest.raises(kural.TeslimHata) as e:
        kural.zip_ac(sirli)
    assert e.value.kod == "SIR"
    acik = _yeniden(veri, lambda ad, b: kotu(ad, b, "cikti/not.md", b"mail ali@ornek.com"))
    with pytest.raises(kural.TeslimHata) as e:
        kural.zip_ac(acik)
    assert e.value.kod == "MASKE"
    with pytest.raises(kural.TeslimHata):
        kural.zip_ac(b"not a zip")


def test_access_and_feedback_into_the_eighth_step() -> None:
    assert kural.erisim_var({"erisim": "herkes"}, "")
    davet = kural.davet_uret()
    assert kural.erisim_var({"erisim": "davetli", "davet": davet}, davet)
    assert not kural.erisim_var({"erisim": "davetli", "davet": davet}, "")
    assert not kural.erisim_var({"erisim": "davetli", "davet": ""}, "")
    r = kural.geri_bildirim("duzeltme", "renk koyu, ali@ornek.com", 2, "tsl-abc123", "Hedef", "Teslim v2")
    assert r["tuttu"] is False and r["kaynak"] == "teslim" and "ali@ornek.com" not in r["gercek"]
    P = [{"id": "p-a"}, {"id": "p-b"}]
    kural.projeye_ekle(P, "p-a", r)
    kural.projeye_ekle(P, "p-a", r)  # the same answer twice lands once
    kural.projeye_ekle(P, "p-yok", r)
    assert P[0]["olcumler"] == [r] and "olcumler" not in P[1]
    with pytest.raises(kural.TeslimHata):
        kural.geri_bildirim("belki", "", 1, "tsl-abc123", "", "")


def test_store_root_is_the_only_place_written(tmp_path: Path) -> None:
    d = kural.Depo(str(tmp_path / "kok"))
    with pytest.raises(kural.TeslimHata):
        d.kayit("../../etc")
    d.kaydet("tsl-abc123", {"id": "tsl-abc123", "surumler": []})
    assert sorted(os.listdir(tmp_path / "kok")) == ["tsl-abc123"]
